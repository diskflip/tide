#include "TideCharacter.h"
#include "TideArrow.h"
#include "Camera/CameraComponent.h"
#include "Components/SplineMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

void ATideCharacter::CreateBow()
{
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Yew(TEXT("/Game/Keep/SM_Yew.SM_Yew"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Thread(TEXT("/Game/Keep/SM_String.SM_String"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Arrow(TEXT("/Game/Keep/SM_Bodkin.SM_Bodkin"));
    Bow=CreateDefaultSubobject<USplineMeshComponent>(TEXT("Yew"));
    Bow->SetForwardAxis(ESplineMeshAxis::Z,false);
    Bow->SetSplineUpDir(FVector::RightVector,false);
    Bow->SetBoundaryMin(-82,false);
    Bow->SetBoundaryMax(82,false);
    auto Fit=[this](UStaticMeshComponent* Part,UStaticMesh* Mesh)
    {
        Part->SetupAttachment(Camera);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetStaticMesh(Mesh);
        Part->SetCastShadow(false);
        Part->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
        Part->SetVisibility(false);
    };
    static ConstructorHelpers::FObjectFinder<UStaticMesh> GripGlove(TEXT("/Game/Keep/SM_BowGlove.SM_BowGlove"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> PullGlove(TEXT("/Game/Keep/SM_StringGlove.SM_StringGlove"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cuff(TEXT("/Game/Keep/SM_Vambrace.SM_Vambrace"));
    BowHand=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Bow hand"));
    DrawHand=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("String hand"));
    LeftSleeve=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Left bracer"));
    RightSleeve=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Right bracer"));
    Fit(BowHand,GripGlove.Object);
    Fit(DrawHand,PullGlove.Object);
    Fit(LeftSleeve,Cuff.Object);
    Fit(RightSleeve,Cuff.Object);
    Fit(Bow,Yew.Object);
    Nocked=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Nocked"));
    Fit(Nocked,Arrow.Object);
    for (int32 I=0;I<2;++I)
    {
        Strings.Add(CreateDefaultSubobject<UStaticMeshComponent>(I ? TEXT("Upper string") : TEXT("Lower string")));
        Fit(Strings.Last(),Thread.Object);
    }
}

void ATideCharacter::EquipBow(bool Active)
{
    bBowActive=Active;
    bPulling=false;
    Tension=0;
    Reload=BowLift=FollowThrough=0;
    BowHand->SetVisibility(Active);
    DrawHand->SetVisibility(Active);
    LeftSleeve->SetVisibility(Active);
    RightSleeve->SetVisibility(Active);
    Blade->SetVisibility(!Active);
    Bow->SetVisibility(Active);
    Nocked->SetVisibility(Active);
    for (auto* Part : {Strings[0].Get(),Strings[1].Get()}) Part->SetVisibility(Active);
    if (Active) UpdateBow(0);
}

void ATideCharacter::UpdateBow(float Dt)
{
    Reload=FMath::Max(0.f,Reload-Dt);
    BowLift=FMath::Min(1.f,BowLift+Dt/.44f);
    Tension=FMath::Clamp(Tension+Dt*(bPulling?1.12f:-21.f),0.f,1.f);
    const double D=FMath::SmoothStep(0.f,1.f,Tension);
    const double ShotAge=NockDuration-Reload;
    // The limbs spring back before the supporting arm lowers.
    const double Hold=FollowThrough*(1-FMath::SmoothStep(.095,.49,ShotAge));
    const double Raise=FMath::Max(Hold,double(FMath::SmoothStep(0.f,.79f,Tension)));
    const double Low=1-Raise;
    const double Lift=FMath::SmoothStep(0.f,1.f,BowLift);
    const double Walk=FMath::Min(GetVelocity().Size2D()/SprintSpeed,1.)*(1-.83*Raise);
    BowPace+=Dt*GetVelocity().Size2D()*.021;
    const double Bob=(.48-.32*Raise)*FMath::Sin(GetWorld()->GetTimeSeconds()*1.81)+1.8*Walk*FMath::Sin(2*BowPace);
    const double Kick=FollowThrough*FMath::Exp(-14*ShotAge)*FMath::Sin(42*ShotAge);
    const FVector Grip(48+17*Raise+Kick,-21+13*Raise+2.7*Walk*FMath::Sin(BowPace),
        -18.5+8.5*Raise+Bob+2*Kick-38*(1-Lift));
    const FQuat Tilt=FRotator(5*Low+4*Kick,-14-29*Low,15+43*Low+6*Kick).Quaternion();
    Bow->SetRelativeLocationAndRotation(Grip,Tilt);
    const FQuat Grasp=Tilt*FQuat(FVector::UpVector,FMath::DegreesToRadians(11.+12*Low));
    BowHand->SetRelativeLocationAndRotation(Grip,Grasp);
    const double Bend=17+21*D, Span=82-10*D;
    Bow->SetStartAndEnd({-Bend,0,-Span},{4*Bend,0,2*Span},
                        {-Bend,0,Span},{-4*Bend,0,2*Span},true);
    // The nock follows the serving; the shaft passes over the gloved thumb.
    const FVector Rest=Grip+Tilt.RotateVector(FVector(0,2.65,5.59));
    const FVector Nock=Grip+Tilt.RotateVector(FVector(-Bend-29*D,0,5.59-2*D));
    for (int32 I=0;I<2;++I)
    {
        const FVector Delta=Grip+Tilt.RotateVector(FVector(-Bend,0,(I?1:-1)*(Span-2)))-Nock;
        Strings[I]->SetRelativeLocationAndRotation(Nock,Delta.Rotation());
        Strings[I]->SetRelativeScale3D(FVector(Delta.Size()/100,1,1));
    }

    // Release toward the cheek, then bring a new arrow up from below the frame.
    const double Away=FMath::SmoothStep(0.f,.31f,Reload);
    const double Return=FMath::SmoothStep(0.,.32,ShotAge);
    const FVector Reach=FMath::Lerp(ReleaseAnchor,Nock+Away*FVector(-8,44,-43),Return);
    const FQuat Hook=FRotator(-13*Away,-12-8*Low+31*Away,13+25*Low-47*Away).Quaternion();
    DrawHand->SetRelativeLocationAndRotation(Reach,Hook);
    FRotator Aim=(Rest-Nock).Rotation();
    Aim.Pitch+=12*Away;
    Aim.Yaw+=68*Away;
    Aim.Roll=15+26*Low;
    Nocked->SetVisibility(Reload<.39f);
    Nocked->SetRelativeLocationAndRotation(Reach+Aim.Vector()*79,Aim);

    // Orient each cuff at the wrist independently of the angle of the stave.
    const FVector Wrist=Grip+Grasp.RotateVector(FVector(-11.48,-3.,-.9));
    const FVector Pull=Reach+Hook.RotateVector(FVector(-9.65,7.45,-1.73));
    LeftSleeve->SetRelativeLocationAndRotation(Wrist,(Wrist-FVector(6,-43,-35)).Rotation());
    RightSleeve->SetRelativeLocationAndRotation(Pull,(Pull-FVector(-4,39,-30)).Rotation());
}

void ATideCharacter::Loose()
{
    if (!bBowActive || !bPulling) return;
    bPulling=false;
    const FVector Eye=Camera->GetComponentLocation()-Camera->GetRightVector()*6-Camera->GetUpVector()*4;
    const FVector Aim=Camera->GetForwardVector();
    FActorSpawnParameters Params;
    Params.Owner=this;
    Params.Instigator=this;
    if (auto* Shot=GetWorld()->SpawnActor<ATideArrow>(Eye,Aim.Rotation(),Params))
    {
        Shot->Launch(Nocked->GetStaticMesh(),Aim*(1280+4870*Tension)+GetVelocity());
        ReleaseAnchor=DrawHand->GetRelativeLocation();
        FollowThrough=FMath::SmoothStep(0.f,.79f,Tension);
        Reload=NockDuration;
        Nocked->SetVisibility(false);
    }
}
