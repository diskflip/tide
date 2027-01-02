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
    Reload=0;
    Blade->SetVisibility(!Active);
    Bow->SetVisibility(Active);
    Nocked->SetVisibility(Active);
    for (auto* Part : {Strings[0].Get(),Strings[1].Get()}) Part->SetVisibility(Active);
    if (Active) UpdateBow(0);
}

void ATideCharacter::UpdateBow(float Dt)
{
    Reload=FMath::Max(0.f,Reload-Dt);
    Tension=FMath::Clamp(Tension+Dt*(bPulling?1.12f:-17.f),0.f,1.f);
    const double D=FMath::SmoothStep(0.f,1.f,Tension);
    const double Raise=FMath::SmoothStep(0.f,.71f,Tension);
    const double Bob=FMath::Sin(GetWorld()->GetTimeSeconds()*1.8)*.46*(1-D);
    const double Kick=FMath::Sin(Reload*28)*Reload*Reload*4;
    const FVector Grip(56+18*Raise,-21+11*Raise,-23+13*Raise+Bob+Kick);
    const FQuat Tilt=FRotator(0,0,32-23*Raise).Quaternion();
    Bow->SetRelativeLocationAndRotation(Grip,Tilt);
    // Cubic limbs shorten as they bend. Tangents preserve the grip at the midpoint.
    const double Bend=17+21*D, Span=82-10*D;
    Bow->SetStartAndEnd({-Bend,0,-Span},{4*Bend,0,2*Span},
                        {-Bend,0,Span},{-4*Bend,0,2*Span},true);
    // Keep the shaft on the right of the stave and just below the sight line.
    const FVector Rest=Grip+Tilt.RotateVector(FVector(0,2.65,6.3));
    const FVector Nock=Rest+FVector(-17-49*D,-1.8,-.8);
    for (int32 I=0;I<2;++I)
    {
        const FVector Delta=Grip+Tilt.RotateVector(FVector(-Bend,0,(I?1:-1)*(Span-2)))-Nock;
        Strings[I]->SetRelativeLocationAndRotation(Nock,Delta.Rotation());
        Strings[I]->SetRelativeScale3D(FVector(Delta.Size()/100,1,1));
    }
    Nocked->SetVisibility(Reload<.27f);
    FRotator Aim=(Rest-Nock).Rotation();
    Aim.Pitch-=Reload*23;
    Nocked->SetRelativeLocationAndRotation(Nock+Aim.Vector()*79,Aim);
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
        Reload=.56f;
        Nocked->SetVisibility(false);
    }
}
