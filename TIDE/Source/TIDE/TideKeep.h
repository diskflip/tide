#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TideKeep.generated.h"

class UPointLightComponent;
class ATidalBasin;

// Origin is the centre of the outside threshold at finished floor height.
UCLASS()
class ATideKeep : public AActor
{
    GENERATED_BODY()
public:
    ATideKeep();
    void ConnectOcean(UTexture2D* Grid, UMaterialInstanceDynamic* Ocean);
    void UpdateSea(ATidalBasin& Basin, float Dt, float Clock, bool CanOpen);
    UStaticMeshComponent* GetSword() const { return Sword; }
    bool IsDry(FVector P) const;
    UFUNCTION(BlueprintPure,Category="Keep")
    float GateOpening() const { return Travel; }

private:
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Masonry;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Gate;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Glazing;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UBoxComponent> Seal;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Glass;
    UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> WindowLights;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Citadel;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Barracks;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Table;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Sword;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Kit;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Runoff;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> HandLamp;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Streams;
    bool bDeparted=false, bEquipped=false;
    float Travel=0;
    bool bLocked=true;
};
