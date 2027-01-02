#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TideArrow.generated.h"

// The mesh origin is the point, so each swept segment follows the arrowhead.
UCLASS()
class ATideArrow : public AActor
{
    GENERATED_BODY()
public:
    ATideArrow();
    static FVector AimVelocity(FVector Target,double Speed,double Gravity);
    void Launch(UStaticMesh* Shape,FVector Speed);
    void Tick(float Dt) override;
private:
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Shaft;
    FVector Flight=FVector::ZeroVector;
    int32 Bounces=0;
};
