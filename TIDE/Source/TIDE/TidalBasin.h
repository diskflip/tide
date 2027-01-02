#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WaterField.h"
#include "ProceduralMeshComponent.h"
#include "TidalBasin.generated.h"

// UE 5.9 includes the provider's mesh ID in the Chaos derived-data key.
// A plain procedural mesh supplies an empty ID, even when the seabed changes.
UCLASS()
class UTideShelfComponent : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    FString GeometryId;
    virtual void GetMeshId(FString& OutMeshId) override { OutMeshId=GeometryId; }
};

UCLASS(Config=Game)
class ATidalBasin : public AActor
{
    GENERATED_BODY()
public:
    ATidalBasin();
    void PostInitializeComponents() override;
    void Tick(float Seconds) override;

    // UE world centimetres, seconds. Register a single rigid body with a box hull.
    UFUNCTION(BlueprintCallable, Category="Ocean")
    void RegisterHull(UPrimitiveComponent* Body, FVector HalfSizeCm);
    UFUNCTION(BlueprintPure, Category="Ocean")
    float WaterHeight(FVector Location) const;
    UFUNCTION(BlueprintPure, Category="Ocean")
    FVector WaterVelocity(FVector Location) const;
    UFUNCTION(BlueprintPure, Category="Ocean")
    float WakeHeight(FVector Location) const;

private:
    FWaterField Field;
    UPROPERTY() TObjectPtr<class ATideKeep> Keep;
    UPROPERTY() TObjectPtr<UTexture2D> OceanGrid;
    UPROPERTY() TObjectPtr<UTexture2D> WakeGrid;
    TMap<TWeakObjectPtr<UPrimitiveComponent>,FVector> Hulls;
    float CurrentLevel=0, Drawdown=0, FieldDt=0;
    void FloatHulls(float Dt);
    UPROPERTY(VisibleAnywhere) TObjectPtr<UTideShelfComponent> Bed;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UProceduralMeshComponent> Surface;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UExponentialHeightFogComponent> DepthFog;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UPostProcessComponent> Underwater;
    UPROPERTY(EditAnywhere, Category="Ocean") TObjectPtr<UMaterialInterface> SeaMaterial;
    UPROPERTY(EditAnywhere, Category="Ocean") TObjectPtr<UMaterialInterface> ShelfMaterial;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Sea;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Shelf;

    UPROPERTY(Config) float HighLevel;
    UPROPERTY(Config) float LowLevel;
    UPROPERTY(Config) float HighSeconds;
    UPROPERTY(Config) float RetreatSeconds;
    UPROPERTY(Config) float LowSeconds;
    UPROPERTY(Config) float ReturnSeconds;
    UPROPERTY(Config) float RetreatSpeed;
    UPROPERTY(Config) float ReturnSpeed;
    UPROPERTY(Config) float CrestHeight;
    UPROPERTY(Config) float Swell;
    UPROPERTY(Config) float Foam;
    UPROPERTY(Config) float Clarity;

    enum Phase { High, Retreat, Low, Return };
    int32 Stage = High;
    float Elapsed = 0;
    float ReturnStart = 0;
    float Clock = 0;
    UPROPERTY(EditAnywhere, Category="Shore") TArray<TObjectPtr<UStaticMesh>> Woodland;
    UPROPERTY(EditAnywhere, Category="Shore") TArray<TObjectPtr<UStaticMesh>> Wrack;
    struct FStrandedFish
    {
        class USplineMeshComponent* Body;
        FVector Ground;
        float RestHeight, Delay, Age=0, Duration=0, Hop=0, Twist=0;
    };
    UPROPERTY() TArray<TObjectPtr<UStaticMesh>> FishMeshes;
    TArray<FStrandedFish> Stranded;
    FRandomStream FishRandom{9307};
    void StrandFish();
    void UpdateFish(float Dt,const FVector& Eye);
    void BuildWoodland();
    void BuildShelf();
    float BedHeight(float X, float Y) const;
    void UpdateWater(float Progress,float Dt);
};
