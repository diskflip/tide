#include "TidalBasin.h"
#include "Components/SplineMeshComponent.h"

void ATidalBasin::StrandFish()
{
    if (FishMeshes.Num()!=3) return;
    // Small pockets left behind along the landing and in the two tidal cuts.
    const FVector2D Pockets[]={{18,1},{24,-5},{32,6},{46,9},{62,-8},{70,23},
        {81,-7},{94,-21},{119,-15},{146,7},{164,24},{192,33}};
    FRandomStream& R=FishRandom;
    for (const FVector2D& Pocket:Pockets)
    {
        const int Count=R.RandRange(4,8);
        for (int i=0;i<Count;++i)
        {
            const float X=820+Pocket.X+R.FRandRange(-2,2);
            const float Y=Pocket.Y+R.FRandRange(-2.6,2.6);
            const FVector At=FVector(X,Y,BedHeight(X,Y))*100;
            FHitResult Hit;
            const FVector Above(0,0,400);
            if (!Bed->LineTraceComponent(Hit,At+Above,At-Above,FCollisionQueryParams::DefaultQueryParam)
                || Hit.ImpactNormal.Z<.84 || Hit.ImpactPoint.Z<LowLevel*100) continue;
            if (Stranded.ContainsByPredicate([&](const FStrandedFish& F){
                return FVector::DistSquared(F.Ground,Hit.ImpactPoint)<85*85;
            })) continue;
            const int Kind=(i+R.RandRange(0,1))%3;
            UStaticMesh* Mesh=FishMeshes[Kind];
            if (!Mesh) continue;
            const float Scale=R.FRandRange(.72f,1.15f)*(Kind==0?.46f:Kind==1?.63f:.82f);
            auto* Body=NewObject<USplineMeshComponent>(this);
            Body->SetupAttachment(Bed);
            Body->SetStaticMesh(Mesh);
            Body->SetMobility(EComponentMobility::Movable);
            Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Body->SetCanEverAffectNavigation(false);
            Body->SetSplineUpDir(FVector::UpVector,false);
            Body->SetStartAndEnd({-50,0,0},{100,0,0},{50,0,0},{100,0,0},false);
            Body->SetVisibility(false);
            Body->RegisterComponent();
            const FVector Up=Hit.ImpactNormal;
            const FQuat Frame=FQuat(Up,R.FRandRange(0,2*PI))*FQuat::FindBetweenNormals(FVector::UpVector,Up);
            const float Rest=-Mesh->GetBoundingBox().Min.Z*Scale*.91f;
            Body->SetWorldTransform(FTransform(Frame,Hit.ImpactPoint+Up*Rest,FVector(Scale)));
            Stranded.Add({Body,Hit.ImpactPoint,Rest,R.FRandRange(0,.98f)});
        }
    }
}

void ATidalBasin::UpdateFish(float Dt,const FVector& Eye)
{
    for (auto& F:Stranded)
    {
        auto* Body=F.Body;
        const bool Exposed=FVector::DistSquared(Eye,F.Ground)<6000*6000 &&
            WaterHeight(F.Ground)<F.Ground.Z+F.RestHeight;
        if (Exposed!=Body->IsVisible()) Body->SetVisibility(Exposed);
        if (!Exposed) continue;
        if (F.Duration==0)
        {
            F.Delay-=Dt;
            if (F.Delay>0) continue;
            F.Age=0;
            F.Hop=FishRandom.FRandRange(1,13)*Body->GetComponentScale().X;
            F.Duration=FMath::Sqrt(8*F.Hop/980.f);
            F.Twist=FishRandom.FRandRange(-.88f,.88f);
        }
        F.Age+=Dt;
        // A short contraction plants the tail. Unwind through the jump,
        // with a smaller rebound after the flank hits the ground.
        constexpr float Windup=.115f, Settle=.19f;
        const float T=FMath::Clamp((F.Age-Windup)/F.Duration,0.f,1.f);
        const float Lift=4*T*(1-T);
        const float Land=FMath::Clamp((F.Age-Windup-F.Duration)/Settle,0.f,1.f);
        const float Curl=FMath::SmoothStep(0.f,Windup,F.Age)*(1-FMath::SmoothStep(0.f,.8f,T))
            +.27f*FMath::Sin(PI*Land);
        Body->SetStartRoll(-F.Twist*Lift*.33f,false);
        Body->SetEndRoll(F.Twist*(Lift+.32f*Curl),false);
        Body->SetStartAndEnd({-50+3*Curl,0,7*Curl},{100,0,-37*Curl},
            {50-18*Curl,4*F.Twist*Curl,29*Curl},{100-40*Curl,0,113*Curl},true);
        Body->SetWorldLocation(F.Ground+Body->GetUpVector()*(F.RestHeight+F.Hop*Lift));
        if (Land>=1)
        {
            F.Duration=0;
            F.Delay=FishRandom.FRand()<.36f ? FishRandom.FRandRange(.06,.32) : FishRandom.FRandRange(1.1,5.8);
        }
    }
}
