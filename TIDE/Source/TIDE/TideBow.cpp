#include "TideCharacter.h"
#include "TideArrow.h"
#include "Camera/CameraComponent.h"
#include "Components/SplineMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

void ATideCharacter::CreateBow()
{
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Yew(TEXT("/Game/Keep/SM_Warbow.SM_Warbow"));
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
    static ConstructorHelpers::FObjectFinder<UStaticMesh> GripMesh(TEXT("/Game/Keep/SM_ArcherHold.SM_ArcherHold"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> PullMesh(TEXT("/Game/Keep/SM_ArcherPull.SM_ArcherPull"));
    BowHand=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Bow hand"));
    DrawHand=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("String hand"));
    Fit(BowHand,GripMesh.Object);
    Fit(DrawHand,PullMesh.Object);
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
    DrawClock=Reload=BowLift=FollowThrough=0;
    BowHand->SetVisibility(Active);
    DrawHand->SetVisibility(Active);
    Blade->SetVisibility(!Active);
    Bow->SetVisibility(Active);
    Nocked->SetVisibility(Active);
    for (auto* Part : {Strings[0].Get(),Strings[1].Get()}) Part->SetVisibility(Active);
    if (Active) UpdateBow(0);
}

static double DrawFraction(float Tension)
{
    return FMath::SmoothStep(0.f,1.f,Tension);
}

void ATideCharacter::UpdateBow(float Dt)
{
    Reload=FMath::Max(0.f,Reload-Dt);
    BowLift=FMath::Min(1.f,BowLift+Dt/.44f);
    // Laying the arrow on the rest precedes loading the limbs. The supporting
    // arm follows through independently while the string springs forward.
    if (Reload<=0)
    {
        DrawClock=FMath::Clamp(DrawClock+Dt*(bPulling ? 1.f : -1.6f),0.f,NockDuration+PullDuration);
        Tension=FMath::Max(0.f,(DrawClock-NockDuration)/PullDuration);
    }
    else Tension=FMath::Max(0.f,Tension-23*Dt);
    const double D=DrawFraction(Tension);
    const double ShotAge=Recovery-Reload;
    const double Hold=FollowThrough*(1-FMath::SmoothStep(.105,.54,ShotAge));
    const double Raise=FMath::Max(Hold,double(FMath::SmoothStep(0.f,.89f,DrawClock)));
    const double Low=1-Raise;
    const double Lift=FMath::SmoothStep(0.f,1.f,BowLift);
    const double Walk=FMath::Min(GetVelocity().Size2D()/SprintSpeed,1.)*Low;
    BowPace+=Dt*GetVelocity().Size2D()*.021;
    const double Bob=(.44-.36*Raise)*FMath::Sin(GetWorld()->GetTimeSeconds()*1.81)+1.6*Walk*FMath::Sin(2*BowPace);
    const double Kick=FollowThrough*FMath::Exp(-16*ShotAge)*FMath::Sin(39*ShotAge);
    // Roll upright late, after the hand is under the target. Leave the camera
    // axis open between the arrowhead and the inside edge of the upper limb.
    const double Roll=23+61*(1-FMath::SmoothStep(.08,1.,Raise))+4*Kick;
    const FVector Grip(45+17*Raise+Kick,-21+24.1*Raise+2*Walk*FMath::Sin(BowPace),
        -39+24*Raise+Bob+2*Kick-30*(1-Lift));
    const FQuat Tilt=FRotator(-4*Low+3*Kick,-6-15*Low,Roll).Quaternion();
    Bow->SetRelativeLocationAndRotation(Grip,Tilt);
    const FQuat Grasp=Tilt*FQuat(FVector::UpVector,FMath::DegreesToRadians(-6.+11*Low));
    BowHand->SetRelativeLocationAndRotation(Grip,Grasp);
    const double Bend=17+21*D, Span=82-10*D;
    Bow->SetStartAndEnd({-Bend,0,-Span},{4*Bend,0,2*Span},
                        {-Bend,0,Span},{-4*Bend,0,2*Span},true);
    // The nock follows the serving; the shaft rests beside the grip.
    const FVector Rest=Grip+Tilt.RotateVector(FVector(0,-2.38,5.21));
    const FVector Nock=Grip+Tilt.RotateVector(FVector(-Bend-33*D,0,5.21-2*D));
    for (int32 I=0;I<2;++I)
    {
        const FVector Delta=Grip+Tilt.RotateVector(FVector(-Bend,0,(I?1:-1)*(Span-2)))-Nock;
        Strings[I]->SetRelativeLocationAndRotation(Nock,Delta.Rotation());
        Strings[I]->SetRelativeScale3D(FVector(Delta.Size()/100,1,1));
    }

    // The draw hand brings the next arrow up from the right on demand.
    // Let go toward the cheek instead of following the accelerating string.
    const double Away=1-FMath::SmoothStep(.015,double(NockDuration),double(DrawClock));
    const FVector Offscreen(19,39,-44);
    const FVector Reach=Reload>0 ?
        FMath::Lerp(ReleaseAnchor,Offscreen,FMath::SmoothStep(0.,.27,ShotAge)) :
        FMath::Lerp(Nock,Offscreen,Away);
    DrawHand->SetVisibility(DrawClock>0 || (Reload>0 && ShotAge<.29));
    const FQuat Hook=FRotator(-12*Away,-13+29*Away,14+10*Low-32*Away).Quaternion();
    DrawHand->SetRelativeLocationAndRotation(Reach,Hook);
    FRotator Aim=(Rest-Nock).Rotation();
    Aim.Pitch+=11*Away;
    Aim.Yaw+=32*Away;
    Aim.Roll=16+18*Low;
    Nocked->SetVisibility(DrawClock>0 && Reload<=0);
    Nocked->SetRelativeLocationAndRotation(Reach+Aim.Vector()*79,Aim);
}

void ATideCharacter::Loose()
{
    if (!bBowActive || !bPulling) return;
    bPulling=false;
    if (Reload>0 || DrawClock<NockDuration) return;
    // Use the player's view at release, including mouse input since the last tick.
    FVector Eye;
    FRotator View;
    GetActorEyesViewPoint(Eye,View);
    if (Controller) Controller->GetPlayerViewPoint(Eye,View);
    const FVector Aim=View.Vector();
    // A single full-draw zero. Partial draws keep the same sight angle,
    // so short pulls fall low and distant shots require deliberate elevation.
    constexpr double FullSpeed=3700, ZeroRange=1800, RestHeight=10;
    const double Speed=FMath::Lerp(400.,FullSpeed,DrawFraction(Tension));
    const FVector Origin=Eye-View.RotateVector(FVector::UpVector)*RestHeight;
    const double FlightTime=ZeroRange/FullSpeed;
    const double Drop=-.5*GetWorld()->GetGravityZ()*FlightTime*FlightTime;
    const FVector Velocity=(Eye-Origin+Aim*ZeroRange+FVector::UpVector*Drop).GetSafeNormal()*Speed;
    FActorSpawnParameters Params;
    Params.Owner=this;
    Params.Instigator=this;
    if (auto* Shot=GetWorld()->SpawnActor<ATideArrow>(Origin,Velocity.Rotation(),Params))
    {
        Shot->Launch(Nocked->GetStaticMesh(),Velocity);
        ReleaseAnchor=DrawHand->GetRelativeLocation();
        FollowThrough=FMath::SmoothStep(0.f,.89f,DrawClock);
        DrawClock=0;
        Reload=Recovery;
        Nocked->SetVisibility(false);
    }
}
