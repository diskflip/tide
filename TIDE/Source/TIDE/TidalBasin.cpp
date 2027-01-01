#include "TidalBasin.h"
#include "TideKeep.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/Texture2D.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PostProcessComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PawnMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

ATidalBasin::ATidalBasin()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostPhysics;
    Bed = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Coast"));
    SetRootComponent(Bed);
    Bed->SetCollisionProfileName(TEXT("BlockAll"));
    Surface = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Water"));
    Surface->SetupAttachment(Bed);
    Surface->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Surface->SetCastShadow(false);
    DepthFog = CreateDefaultSubobject<UExponentialHeightFogComponent>(TEXT("Depth"));
    DepthFog->SetupAttachment(Bed);
    DepthFog->SetVisibility(false);
    DepthFog->SetFogInscatteringColor(FLinearColor(.007f,.092f,.133f));
    DepthFog->SetFogHeightFalloff(.001f);
    Underwater = CreateDefaultSubobject<UPostProcessComponent>(TEXT("Submersion"));
    Underwater->SetupAttachment(Bed);
    Underwater->bUnbound = true;
    Underwater->BlendWeight = 0;
    Underwater->Settings.bOverride_SceneColorTint = true;
    Underwater->Settings.SceneColorTint = FLinearColor(.28f,.78f,.89f);
}

void ATidalBasin::PostInitializeComponents()
{
    Super::PostInitializeComponents();
    if (!GetWorld()->IsGameWorld() || !SeaMaterial || !ShelfMaterial) return;
    BuildShelf();
    Sea = Surface->CreateDynamicMaterialInstance(0, SeaMaterial);
    Shelf = Bed->CreateDynamicMaterialInstance(0, ShelfMaterial);
    Sea->SetScalarParameterValue(TEXT("FoamAmount"), Foam);
    Sea->SetScalarParameterValue(TEXT("Clarity"), Clarity);
    DepthFog->SetFogDensity(.92f/FMath::Max(.1f, Clarity));
    Shelf->SetVectorParameterValue(TEXT("Weather"), FLinearColor(HighLevel,0,0,LowLevel));
    OceanGrid=FWaterField::MakeTexture(Field.NX,Field.NY);
    WakeGrid=FWaterField::MakeTexture(Field.N,Field.N);
    Sea->SetTextureParameterValue(TEXT("OceanGrid"),OceanGrid);
    Shelf->SetTextureParameterValue(TEXT("OceanGrid"),OceanGrid);
    Sea->SetTextureParameterValue(TEXT("WakeGrid"),WakeGrid);
    Keep=Cast<ATideKeep>(UGameplayStatics::GetActorOfClass(this,ATideKeep::StaticClass()));
    if (Keep) Keep->ConnectOcean(OceanGrid,Sea);
    UpdateWater(0,0);
}

float ATidalBasin::BedHeight(float x,float y) const
{
    const float across = x + FMath::SmoothStep(5.f,55.f,x) *
        (7*FMath::Sin(y*.044f)+3*FMath::Sin(y*.113f)+9*FMath::Sin(y*.013f));
    const float undulation = FMath::SmoothStep(10.f,65.f,x) *
        (1.78f*FMath::PerlinNoise2D(FVector2D(x/107,y/75))
         +.61f*FMath::PerlinNoise2D(FVector2D(x/21,y/34))
         +.18f*FMath::PerlinNoise2D(FVector2D(x/8,y/12)));
    return -14.f*FMath::SmoothStep(3.f,73.f,across)
        -.036f*FMath::Clamp(across-73.f,0.f,3000.f)+undulation;
}

void ATidalBasin::BuildShelf()
{
    // One static collision cook. Concentrate vertices along the path of the bore.
    TArray<float> X, Y;
    for (float x : {-20000.f,-2000.f,-200.f,-30.f}) X.Add(x);
    for (int i=0; i<=900; ++i) X.Add(i*2.f);
    for (int i=301;i<=511;i++) X.Add(i*6.f);
    for (float x : {6000.f,20000.f}) X.Add(x);
    for (int i=-196; i<=196; ++i)
    {
        const float d = FMath::Abs(i);
        Y.Add(FMath::Sign(i)*(d*3.f + .07f*FMath::Square(FMath::Max(0.f,d-85.f))));
    }
    for (float y=1090.f;y<3100.f;y+=24.f) { Y.Insert(-y,0); Y.Add(y); }
    for (float y : {6000.f,20000.f}) { Y.Insert(-y,0); Y.Add(y); }

    TArray<FVector> Points;
    TArray<FVector2D> UV;
    TArray<int32> Indices;
    const int32 Width = X.Num();
    for (float y : Y)
    {
        for (float x : X)
        {
            const float z = BedHeight(x,y);
            const int32 n = Points.Add(FVector(x,y,z)*100);
            UV.Add(FVector2D(z,0));
            if (n>=Width && n%Width) Indices.Append({n-Width-1,n-1,n,n-Width-1,n,n-Width});
        }
    }
    Bed->CreateMeshSection(0,Points,Indices,{},{},{},{},true);
    for (FVector& P : Points) P.Z = 0;
    Surface->CreateMeshSection(0,Points,Indices,{},UV,{},{},false);
}

void ATidalBasin::Tick(float Seconds)
{
    Super::Tick(Seconds);
    if (!Sea) return;
    FieldDt=Seconds;
    Clock += Seconds;
    Elapsed += Seconds;
    const float Duration[] = {HighSeconds, RetreatSeconds/FMath::Max(.01f,RetreatSpeed),
        LowSeconds, ReturnSeconds/FMath::Max(.01f,ReturnSpeed)};
    while (Elapsed >= FMath::Max(.1f,Duration[Stage]))
    {
        Elapsed -= FMath::Max(.1f,Duration[Stage]);
        Stage = (Stage+1)%4;
    }
#if !UE_BUILD_SHIPPING
    if (auto* PC = GetWorld()->GetFirstPlayerController())
    {
        const FKey Keys[] = {EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};
        for (int i=0; i<4; ++i)
            if (PC->WasInputKeyJustPressed(Keys[i])) { Stage=i; Elapsed=0; FieldDt=0; }
        if (PC->WasInputKeyJustPressed(EKeys::Five) && PC->GetPawn())
        {
            // Restart a repeatable shot on the dry shelf, facing offshore.
            APawn* Pawn = PC->GetPawn();
            Pawn->GetMovementComponent()->StopMovementImmediately();
            Pawn->TeleportTo(FVector(11200,0,BedHeight(112,0)*100+102),FRotator::ZeroRotator);
            PC->SetControlRotation(FRotator(11,12,0));
            Stage = Return;
            Elapsed = Duration[Return]*.19f;
            Clock = 0;
            FieldDt=0;
        }
    }
#endif
    UpdateWater(Elapsed/FMath::Max(.1f,Duration[Stage]),Seconds);
}

void ATidalBasin::UpdateWater(float Progress,float Dt)
{
    const bool Advancing = Stage==Return;
    const float Level = Stage==High ? HighLevel : Stage==Retreat ?
        FMath::Lerp(HighLevel,LowLevel,FMath::SmoothStep(0.f,1.f,Progress)) : LowLevel;
    // The offshore ridge is already growing as the seabed emerges. Low tide
    // ends at the exact height and position where the fast approach starts.
    const float Growth = Stage==High ? 0.f : Stage==Retreat ? .22f*Progress :
        Stage==Low ? .22f+.78f*Progress : 1.f;
    // Travel continuously throughout low water, then run up the shelf.
    const float Front = 2620.f-1390.f*Growth-(Advancing ? 1730.f*Progress : 0.f);
    const float Crest = CrestHeight*Growth*FMath::SmoothStep(-500.f,15.f,Front);
    CurrentLevel=Level;
    Drawdown=Stage==Retreat ? 2.4f*FMath::Sin(PI*Progress) : 0;
    Field.Generate(Level,HighLevel,Front,Crest,Clock,Swell);
    auto* PC=GetWorld()->GetFirstPlayerController();
    FVector Eye=FVector::ZeroVector;
    FRotator Rotation;
    if (PC && PC->GetPawn()) PC->GetPlayerViewPoint(Eye,Rotation);
    Field.Step(Dt,FVector2D(Eye.X,Eye.Y)*.01);
    if (Dt>0) FloatHulls(Dt);
    Field.Upload(OceanGrid,WakeGrid);
    Sea->SetVectorParameterValue(TEXT("Tide"), FLinearColor(Level,Front,Growth,Crest));
    Shelf->SetVectorParameterValue(TEXT("Tide"), FLinearColor(Level,Front,Growth,Crest));
    Sea->SetVectorParameterValue(TEXT("Weather"), FLinearColor(HighLevel,Clock,Swell,LowLevel));
    Sea->SetVectorParameterValue(TEXT("WakeOrigin"),FLinearColor(Field.Origin.X,Field.Origin.Y,0,0));
    if (Keep) Keep->UpdateSea(*this,Dt,Clock,(Stage==Retreat || Stage==Low) && Front>1480);
    if (!PC || !PC->GetPawn()) return;
    const float sea=WaterHeight(Eye)*.01f;
    const float blend=Keep && Keep->IsDry(Eye) ? 0.f : FMath::SmoothStep(-.1f,.18f,sea-float(Eye.Z*.01));
    Underwater->BlendWeight=blend;
    DepthFog->SetVisibility(blend>0);
    DepthFog->SetFogMaxOpacity(blend);
}

float ATidalBasin::WaterHeight(FVector P) const
{
    if (Keep && Keep->IsDry(P) && P.X<Keep->GetActorLocation().X) return Keep->GetActorLocation().Z-100;
    return 100*Field.Sample(P.X*.01,P.Y*.01);
}

float ATidalBasin::WakeHeight(FVector P) const
{
    return 100*Field.Wake(P.X*.01,P.Y*.01);
}

FVector ATidalBasin::WaterVelocity(FVector P) const
{
    if (Keep && Keep->IsDry(P)) return FVector::ZeroVector;
    const float x=P.X*.01,y=P.Y*.01;
    const float bed=BedHeight(x,y);
    const float height=Field.Sample(x,y);
    if (height<=bed) return FVector::ZeroVector;
    // Shallow-water current estimate, bounded independently of preview time compression.
    const float depth=FMath::Max(1.f,height-bed);
    const float flux=(height-CurrentLevel)*FMath::Sqrt(9.81f/depth);
    const float slopeX=(Field.Sample(x+3,y)-Field.Sample(x-3,y))/6;
    const float slopeY=(Field.Sample(x,y+5)-Field.Sample(x,y-5))/10;
    const float speed=FMath::Clamp(Drawdown-flux,-16.f,5.f);
    // Kinematic surface condition: vertical speed follows the moving water,
    // including transport across a slope. Ignore discontinuous debug seeks.
    const float lateral=FMath::Clamp(-4*slopeY,-5.f,5.f);
    const float vertical=Field.RiseRate(x,y,FieldDt)+speed*slopeX+lateral*slopeY;
    return FVector(speed,lateral,FMath::Clamp(vertical,-32.f,42.f))*100;
}

void ATidalBasin::RegisterHull(UPrimitiveComponent* Body,FVector HalfSizeCm)
{
    if (IsValid(Body) && HalfSizeCm.GetMin()>0) Hulls.Add(Body,HalfSizeCm);
}

void ATidalBasin::FloatHulls(float Dt)
{
    for (auto It=Hulls.CreateIterator();It;++It)
    {
        auto* Body=It.Key().Get();
        if (!Body) { It.RemoveCurrent(); continue; }
        if (!Body->IsSimulatingPhysics()) continue;
        const FVector H=It.Value();
        const float mass=Body->GetMass();
        // Four vertical water columns. 1 cm^3 of water weighs 0.001 kg.
        const float columnMass=2*H.X*H.Y*H.Z*.001;
        for (int i=0;i<4;i++)
        {
            const FVector P=Body->GetComponentTransform().TransformPositionNoScale(
                FVector((i&1 ? .61 : -.61)*H.X,(i&2 ? .61 : -.61)*H.Y,0));
            const float immersion=FMath::Clamp(float((WaterHeight(P)-P.Z+H.Z)/(2*H.Z)),0.f,1.f);
            if (immersion<=0) continue;
            const FVector Relative=WaterVelocity(P)-Body->GetPhysicsLinearVelocityAtPoint(P);
            const float coupling=FMath::Min(1.f,immersion*2);
            const FVector Drag=Relative*FVector(2.1,2.1,9.0)*(mass*.25*coupling);
            const float lift=FMath::Min(columnMass*immersion,mass)*-GetWorld()->GetGravityZ();
            Body->AddForceAtLocation(Drag+FVector(0,0,lift),P);
            const float impact=FMath::Clamp(float(Relative.Z*.01+Relative.Size2D()*.002),-2.f,2.f);
            Field.Disturb(FVector2D(P.X,P.Y)*.01,impact*Dt*.43f*immersion);
        }
    }
}
