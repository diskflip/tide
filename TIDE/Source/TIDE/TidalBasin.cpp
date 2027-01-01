#include "TidalBasin.h"
#include "TideKeep.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/Texture2D.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PostProcessComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PawnMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/Crc.h"

ATidalBasin::ATidalBasin()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostPhysics;
    Bed = CreateDefaultSubobject<UTideShelfComponent>(TEXT("Coast"));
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
    BuildWoodland();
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

namespace
{
    // Centre of the dry spur running out from the gate, in metres.
    float Spur(float d)
    {
        return 15*FMath::Sin(d*.044f)*FMath::SmoothStep(16.f,80.f,d)
            + 80*FMath::SmoothStep(120.f,320.f,d);
    }

    float Headlands(float d,float y)
    {
        if (d<9 || d>1120 || FMath::Abs(y)>920) return 0;
        const float glade=FVector2D(d-320,y-100).Size();
        if (glade<=104) return 0;
        auto noise=[=](float span) {return FMath::PerlinNoise2D({(d+241)/span,(y-73)/span});};
        const float broad=noise(78), crags=noise(24), grit=noise(8);
        const float rough=31*broad+10*crags+3*grit;
        // A descending neck of land between two scoured inlets.
        const float distance=FMath::Abs(y-Spur(d));
        const float side=FMath::SmoothStep(5.f,26.f,distance+crags*5);
        const float descent=FMath::SmoothStep(9.f,62.f,d)*(1-FMath::SmoothStep(105.f,215.f,d));
        float relief=-descent*(10+side*5);
        const float channel=y<Spur(d) ? -45-19*FMath::Sin(d*.038f) : 58+23*FMath::Cos(d*.035f);
        relief-=side*(1-FMath::SmoothStep(6.f,31.f,FMath::Abs(y-channel+rough*.44f)))
            *FMath::SmoothStep(26.f,72.f,d)*(1-FMath::SmoothStep(165.f,264.f,d))*15;

        // Wave-cut benches, tilted high ground and distant stacks. Warp each
        // contour before cutting the scarps so their faces break independently.
        const float u=d+rough, v=y+22*noise(53)+9*grit;
        auto tor=[=](float cx,float cy,float rx,float ry,float height)
        {
            const float r=FMath::Sqrt(FMath::Square((u-cx)/rx)+FMath::Square((v-cy)/ry));
            if (r>=1.28f) return 0.f;
            const float bench=1-FMath::SmoothStep(.55f,1.28f,r);
            const float cap=1-FMath::SmoothStep(.55f,.73f,r+.08f*crags);
            return height*(.50f*bench+.28f*cap+.22f*FMath::Max(0.f,1-r))
                +bench*(6*crags+2*grit);
        };
        float cliffs=tor(120,-118,100,54,31)+tor(191,138,90,64,46)
            +tor(308,-190,148,96,63)+tor(407,-103,66,48,48)
            +tor(412,283,166,107,76)+tor(560,-370,264,129,95)
            +tor(701,366,206,146,103)+tor(836,-206,141,91,79)
            +tor(530,63,68,49,49)+tor(605,103,34,31,66);
        const float shoulders=FMath::SmoothStep(42.f,148.f,distance);
        relief+=shoulders*(15*broad+4*crags+1.6f*grit+6)
            *(1-FMath::SmoothStep(480.f,890.f,FMath::Sqrt(d*d+y*y)));
        return (relief+cliffs)*FMath::SmoothStep(104.f,148.f,glade)
            *FMath::SmoothStep(9.f,28.f,d);
    }
}

float ATidalBasin::BedHeight(float x,float y) const
{
    const float across = x + FMath::SmoothStep(5.f,55.f,x) *
        (7*FMath::Sin(y*.044f)+3*FMath::Sin(y*.113f)+9*FMath::Sin(y*.013f));
    const float undulation = FMath::SmoothStep(10.f,65.f,x) *
        (1.78f*FMath::PerlinNoise2D(FVector2D(x/107,y/75))
         +.61f*FMath::PerlinNoise2D(FVector2D(x/21,y/34))
         +.18f*FMath::PerlinNoise2D(FVector2D(x/8,y/12)));
    // Scoured banks around the keep. Blend back to the original shelf at the
    // foundations, the foot of the steps and the stag's clearing.
    float bank = 0;
    const float dx = x-820;
    const float radius = FMath::Sqrt(dx*dx+y*y);
    if (radius<430)
    {
        const float walls = FMath::Max3(dx,-dx-65,FMath::Abs(y)-106);
        const float path = FMath::Abs(y-Spur(dx));
        const float glade = FVector2D(x-1140,y-100).Size();
        const float mask = FMath::SmoothStep(6.f,31.f,walls)
            * FMath::SmoothStep(108.f,151.f,glade)
            * (1-FMath::SmoothStep(305.f,430.f,radius));
        bank = mask * (.75f + 6.5f*FMath::PerlinNoise2D({x/40,y/31})
            + 1.55f*FMath::PerlinNoise2D({x/11,y/13})
            + .36f*FMath::PerlinNoise2D({x/5,y/5}))
            * (.24f+.76f*FMath::SmoothStep(3.f,16.f,path));
    }
    return Headlands(dx,y)+bank-14.f*FMath::SmoothStep(3.f,73.f,across)
        -.036f*FMath::Clamp(across-73.f,0.f,3000.f)+undulation;
}

void ATidalBasin::BuildWoodland()
{
    if (Woodland.IsEmpty()) return;
    FRandomStream rng(1389);
    TArray<TArray<FTransform>> stands;
    stands.SetNum(Woodland.Num());
    for (int i=-25;i<=28;++i)
    for (int j=-26;j<=26;++j)
    {
        const float dx = 10*i+rng.FRandRange(-3.6f,3.6f);
        const float y = 10*j+rng.FRandRange(-3.6f,3.6f);
        const float x = dx+820;
        if (dx*dx+y*y>285*285 || (dx<7 && dx>-71 && FMath::Abs(y)<111)) continue;
        if (FVector2D(x-1140,y-100).Size()<108) continue;
        if (dx>0 && FMath::Abs(y-Spur(dx))<9) continue;
        // Open the near sightline from the landing, keeping trees on the rims.
        if (dx>0 && dx<88 && FMath::Abs(y-.12f*dx)<10+.23f*dx) continue;
        const float grove = FMath::PerlinNoise2D({x/49,y/41});
        if (rng.FRand()>.48f+.65f*grove) continue;
        const float size = rng.FRandRange(.56f,1.36f);
        const float width = size*rng.FRandRange(.87f,1.24f);
        const FRotator tilt(rng.FRandRange(-6,6),rng.FRandRange(0,360),rng.FRandRange(-5,5));
        const int species=rng.RandRange(0,Woodland.Num()-1);
        const float z=BedHeight(x,y);
        if (z<LowLevel-1 || FMath::Abs(BedHeight(x+1,y)-z)>.65f ||
            FMath::Abs(BedHeight(x,y+1)-z)>.65f) continue;
        stands[species].Emplace(tilt,FVector(x,y,z-.24f)*100,FVector(width,width,size));
    }
    for (int i=0;i<Woodland.Num();++i)
    {
        if (!Woodland[i]) continue;
        auto* trees=NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
        trees->SetupAttachment(Bed);
        trees->SetStaticMesh(Woodland[i]);
        trees->SetCollisionProfileName(TEXT("BlockAll"));
        trees->SetCanEverAffectNavigation(false);
        trees->RegisterComponent();
        trees->AddInstances(stands[i],false,false,false);
    }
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
    // Interpolate the bed slope across triangles for the world-space sand shader.
    // Surface UVs still carry unmodified depth for the ocean.
    TArray<FVector2D> Slope;
    Slope.Reserve(Points.Num());
    for (int i=0;i<Points.Num();++i)
    {
        const int col=i%Width;
        const FVector dx=Points[col<Width-1 ? i+1 : i]-Points[col>0 ? i-1 : i];
        const FVector dy=Points[i+Width<Points.Num() ? i+Width : i]
            -Points[i>=Width ? i-Width : i];
        Slope.Emplace(-dx.Z/dx.X,-dy.Z/dy.Y);
    }
    Bed->GeometryId=FString::Printf(TEXT("TideShelf_%08x_%08x"),
        FCrc::MemCrc32(Points.GetData(),Points.Num()*sizeof(FVector)),
        FCrc::MemCrc32(Indices.GetData(),Indices.Num()*sizeof(int32)));
    Bed->CreateMeshSection(0,Points,Indices,{},Slope,{},{},true);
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
    while (Stage != Low && Elapsed >= FMath::Max(.1f,Duration[Stage]))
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
    // Hold the end of the retreat until a developer explicitly requests the return.
    if (Stage == Low) Elapsed = 0;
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
