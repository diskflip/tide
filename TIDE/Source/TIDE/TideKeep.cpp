#include "TideKeep.h"
#include "TidalBasin.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"

ATideKeep::ATideKeep()
{
    Masonry=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Fortress"));
    SetRootComponent(Masonry);
    Masonry->SetMobility(EComponentMobility::Static);
    Masonry->SetCollisionProfileName(TEXT("BlockAll"));
    Glazing=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Windows"));
    Glazing->SetupAttachment(Masonry);
    Glazing->SetMobility(EComponentMobility::Static);
    Glazing->SetCastShadow(false);
    Glazing->SetCollisionProfileName(TEXT("BlockAll"));
    Gate=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Floodgate"));
    Gate->SetupAttachment(Masonry);
    Gate->SetMobility(EComponentMobility::Movable);
    Gate->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Seal=CreateDefaultSubobject<UBoxComponent>(TEXT("Seal"));
    Seal->SetupAttachment(Masonry);
    Seal->SetRelativeLocation(FVector(-65,0,320));
    Seal->InitBoxExtent(FVector(48,252,330));
    Seal->SetCollisionProfileName(TEXT("BlockAllDynamic"));

    auto Part=[this](const TCHAR* Name,bool Solid=false)
    {
        auto* Mesh=CreateDefaultSubobject<UStaticMeshComponent>(Name);
        Mesh->SetupAttachment(Masonry);
        Mesh->SetMobility(Solid ? EComponentMobility::Static : EComponentMobility::Movable);
        if (Solid) Mesh->SetCollisionProfileName(TEXT("BlockAll"));
        else Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        return Mesh;
    };
    Citadel=Part(TEXT("Citadel"),true);
    Barracks=Part(TEXT("Barracks"),true);
    Table=Part(TEXT("Table"),true);
    Sword=Part(TEXT("Sword"));
    Sword->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
    Sword->SetCollisionResponseToAllChannels(ECR_Ignore);
    Sword->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    Sword->SetGenerateOverlapEvents(false);
    Kit=Part(TEXT("Kit"));
    Runoff=Part(TEXT("Runoff"));
    Runoff->SetCastShadow(false);
    HandLamp=CreateDefaultSubobject<UPointLightComponent>(TEXT("Lantern"));
    HandLamp->SetupAttachment(Masonry);
    HandLamp->SetMobility(EComponentMobility::Movable);
    HandLamp->SetRelativeLocation(FVector(-331,-205,126));
    HandLamp->SetIntensityUnits(ELightUnits::Candelas);
    HandLamp->SetIntensity(18);
    HandLamp->SetLightColor(FLinearColor(1,.45,.12));
    HandLamp->SetAttenuationRadius(420);
    HandLamp->SetCastShadows(false);

    int LightIndex=0;
    auto Lamp=[this,&LightIndex](FVector P,float Intensity,float Range,FLinearColor Color,bool Shadow)
    {
        auto* Light=CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Light%d"),LightIndex++));
        Light->SetupAttachment(Masonry);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetRelativeLocation(P);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetIntensity(Intensity);
        Light->SetAttenuationRadius(Range);
        Light->SetSourceRadius(18);
        Light->SetLightColor(Color);
        Light->SetCastShadows(Shadow);
        return Light;
    };
    for (int S : {-1,1})
    {
        Lamp(FVector(-307,S*302,284),53,810,FLinearColor(1,.385,.095),true);
        Lamp(FVector(-880,S*1075,348),115,860,FLinearColor(1,.43,.12),false);
        Lamp(FVector(-1610,S*1075,348),108,900,FLinearColor(1,.43,.12),false);
        Lamp(FVector(55,S*303,320),60,600,FLinearColor(1,.43,.12),false);
        WindowLights.Add(Lamp(FVector(-143,S*684,427),40,1130,FLinearColor(.06,.45,1),true));
    }
    Lamp(FVector(-1240,0,775),210,1280,FLinearColor(1,.47,.15),true);
}

void ATideKeep::ConnectOcean(UTexture2D* Grid,UMaterialInstanceDynamic* Ocean)
{
    const FVector P=GetActorLocation();
    Ocean->SetVectorParameterValue(TEXT("KeepOrigin"),FLinearColor(P.X,P.Y,P.Z,1));
    if (Runoff->GetStaticMesh()) Streams=Runoff->CreateDynamicMaterialInstance(0);
    Glass=Glazing->CreateDynamicMaterialInstance(0);
    if (Glass) Glass->SetTextureParameterValue(TEXT("OceanGrid"),Grid);
}

bool ATideKeep::IsDry(FVector P) const
{
    const FVector D=P-GetActorLocation();
    return D.X<=0 && D.X>=-2250 && FMath::Abs(D.Y)<=1220 && D.Z>=-40 && D.Z<1450;
}

void ATideKeep::UpdateSea(ATidalBasin& Basin,float Dt,float Clock,bool CanOpen)
{
    const FVector Origin=GetActorLocation();
    if (Glass) Glass->SetScalarParameterValue(TEXT("FlowTime"),Clock);
    for (int i=0;i<WindowLights.Num();++i)
    {
        const float depth=Basin.WaterHeight(Origin+FVector(0,i==0 ? -684 : 684,0))-Origin.Z;
        const float day=1-FMath::SmoothStep(45.f,840.f,depth);
        WindowLights[i]->SetIntensity(31+day*40);
        WindowLights[i]->SetLightColor(FMath::Lerp(FLinearColor(.105,.52,.82),FLinearColor(.44,.64,.92),day));
    }
    // Close while the approach is still offshore. Manual phase jumps can
    // bypass that warning, so a wet threshold overrides the normal travel time.
    float Water=-BIG_NUMBER;
    for (float y : {-240.f,0.f,240.f})
        Water=FMath::Max(Water,Basin.WaterHeight(Origin+FVector(0,y,0))-float(Origin.Z));
    if (Streams) Streams->SetScalarParameterValue(TEXT("WaterZ"),Origin.Z+Water);
    if (Water>600) bDeparted=false;
    auto* Controller=GetWorld()->GetFirstPlayerController();
    if (APawn* Player=Controller ? Controller->GetPawn() : nullptr)
    {
        const FVector P=Player->GetActorLocation()-Origin;
        // The rack sits at the left jamb. Collect on approach or crossing the sill.
        if (!bEquipped && ((P-FVector(-331,-205,100)).Size()<156 ||
            (P.X>-245 && P.X<0 && FMath::Abs(P.Y)<245 && FMath::Abs(P.Z)<230)))
        {
            Kit->SetVisibility(false);
            HandLamp->AttachToComponent(Player->GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);
            HandLamp->SetRelativeLocation(FVector(44,31,9));
            bEquipped=true;
        }
        if (!bDeparted && !bLocked && P.X>115 && P.X<550 && FMath::Abs(P.Y)<490)
        {
            bDeparted=true;

        }
    }
    const bool Open=!bDeparted && CanOpen && Water < (bLocked ? -170.f : -90.f);
    if (!Open && !bLocked)
    {
        if (auto* PC=GetWorld()->GetFirstPlayerController())
            if (APawn* Pawn=PC->GetPawn())
            {
                FVector P=Pawn->GetActorLocation();
                const FVector D=P-Seal->GetComponentLocation();
                if (FMath::Abs(D.X)<90 && FMath::Abs(D.Y)<292 && FMath::Abs(D.Z)<425)
                {
                    P.X=Seal->GetComponentLocation().X+(D.X>0 ? 110 : -110);
                    Pawn->SetActorLocation(P,true);
                }
            }
        Seal->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
        bLocked=true;
    }
    Travel=Water>=-5 ? 0 : FMath::Clamp(Travel+Dt*(Open ? .37f : -.53f),0.f,1.f);
    Gate->SetRelativeLocation(FVector(0,0,625*FMath::SmoothStep(0.f,1.f,Travel)));
    if (Open && bLocked && Travel>=.49f)
    {
        Seal->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        bLocked=false;
    }
}
