#include "TideArrow.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"

static FVector ArrowAcceleration(FVector Velocity,double Gravity)
{
    return FVector(0,0,Gravity)-Velocity*(Velocity.Size()*.000018);
}

// Find the low arc to the first surface on the camera ray. Project each trial
// onto the sight line. No steering or target tracking occurs after release.
FVector ATideArrow::AimVelocity(FVector Target,double Speed,double Gravity)
{
    const double Range=Target.Size();
    const FVector Aim=Target.GetSafeNormal();
    const FVector Straight=Aim*Speed;
    if (Range<1 || Range>Speed*Speed/FMath::Max(1.,-Gravity)*1.5) return Straight;
    FVector Trial=Straight;
    for (int Pass=0;Pass<10;++Pass)
    {
        FVector P=FVector::ZeroVector,V=Trial;
        constexpr double Step=1./90;
        double Progress=0;
        for (int I=0;I<1200;++I)
        {
            const FVector A=ArrowAcceleration(V,Gravity);
            const FVector Delta=Step*(V+.5*Step*A);
            const double Advance=Delta.Dot(Aim);
            if (Advance<=0) return Straight;
            if (Progress+Advance>=Range)
            {
                P+=Delta*((Range-Progress)/Advance);
                break;
            }
            P+=Delta;
            V+=A*Step;
            Progress+=Advance;
        }
        const FVector Miss=Target-P;
        if (Miss.Size()<.2) return Trial;
        if (Miss.Size()>Range || Miss.Dot(Aim)>1) return Straight;
        Trial=(Trial+Miss*(Speed/Range)).GetSafeNormal()*Speed;
    }
    return Straight;
}

ATideArrow::ATideArrow()
{
    PrimaryActorTick.bCanEverTick=true;
    Shaft=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Arrow"));
    SetRootComponent(Shaft);
    Shaft->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ATideArrow::Launch(UStaticMesh* Shape,FVector Speed)
{
    Shaft->SetStaticMesh(Shape);
    Flight=Speed;
    SetLifeSpan(120);
}

// Resolve the triangle section on mixed meshes (e.g. oak table with metal straps).
static bool IsTimber(const FHitResult& Hit)
{
    auto* Part=Cast<UStaticMeshComponent>(Hit.GetComponent());
    if (!Part || !Part->GetStaticMesh()) return false;
    const FString Name=Part->GetStaticMesh()->GetName();
    if (Name.StartsWith(TEXT("SM_Oak")) || Name.StartsWith(TEXT("SM_Ash")) ||
        Name.StartsWith(TEXT("SM_Willow"))) return true;
    int32 Section=0;
    auto* Finish=Hit.FaceIndex==INDEX_NONE ? nullptr :
        Part->GetMaterialFromCollisionFaceIndex(Hit.FaceIndex,Section);
    if (!Finish) return false;
    const FName Key=Finish->GetFName();
    return Key==TEXT("M_Oak") || Key==TEXT("M_Bark") || Key==TEXT("M_Heartwood") ||
        Key==TEXT("M_Felt") || Key==TEXT("M_Cord");
}

void ATideArrow::Tick(float Dt)
{
    Super::Tick(Dt);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(ArrowFlight),true,GetOwner());
    Query.bReturnFaceIndex=true;
    FVector P=GetActorLocation();
    while (Dt>0)
    {
        const float Step=FMath::Min(Dt,1.f/90);
        const FVector Accel=ArrowAcceleration(Flight,GetWorld()->GetGravityZ());
        const FVector End=P+(Flight+.5*Step*Accel)*Step;
        FHitResult Hit;
        if (!GetWorld()->LineTraceSingleByChannel(Hit,P,End,ECC_Visibility,Query))
        {
            P=End;
            Flight+=Accel*Step;
            Dt-=Step;
            continue;
        }
        const float Used=Step*Hit.Time;
        Flight+=Accel*Used;
        Dt-=Used;
        const FVector N=Hit.ImpactNormal;
        const double Inward=-FVector::DotProduct(Flight,N);
        const bool Wood=IsTimber(Hit);
        if (Wood && Inward>820 && Inward>Flight.Size()*.31 && Bounces==0)
        {
            SetActorLocationAndRotation(Hit.ImpactPoint+Flight.GetSafeNormal()*FMath::Clamp(Inward*.0014,1.,8.),Flight.Rotation());
            AttachToComponent(Hit.GetComponent(),FAttachmentTransformRules::KeepWorldTransform);
            SetActorTickEnabled(false);
            return;
        }
        P=Hit.ImpactPoint+N*.65;
        const FVector Tangent=FVector::VectorPlaneProject(Flight,N);
        Flight=Tangent*(Wood?.48:.68)+N*FMath::Abs(Inward)*(Wood?.13:.31);
        ++Bounces;
        if ((Flight.Size()<185 && N.Z>.53) || Bounces>=12)
        {
            FVector Along=Tangent.GetSafeNormal();
            if (Along.IsNearlyZero()) Along=FVector::CrossProduct(N,FMath::Abs(N.Z)>.9 ? FVector::RightVector : FVector::UpVector).GetSafeNormal();
            SetActorLocationAndRotation(P,Along.Rotation());
            SetActorTickEnabled(false);
            return;
        }
    }
    SetActorLocationAndRotation(P,Flight.Rotation());
}
