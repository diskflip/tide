#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "TideCharacter.generated.h"

UCLASS()
class ATideNotice : public AHUD
{
    GENERATED_BODY()
public:
    void DrawHUD() override;
    void ShowSword() { EquippedAt=GetWorld()->GetTimeSeconds(); }
private:
    double EquippedAt=-10;
};

UCLASS()
class ATideGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ATideGameMode();
};

UCLASS(Config=Game)
class ATideCharacter : public ACharacter
{
    GENERATED_BODY()
public:
    ATideCharacter();
    void BeginPlay() override;
    void Tick(float DeltaSeconds) override;
    void CalcCamera(float Dt,FMinimalViewInfo& View) override;
    void SetupPlayerInputComponent(UInputComponent* Input) override;

private:
    UPROPERTY() TObjectPtr<class UCameraComponent> Camera;
    UPROPERTY() TObjectPtr<class UInputMappingContext> Bindings;
    UPROPERTY(Config) float WalkSpeed;
    UPROPERTY(Config) float SprintSpeed;
    UPROPERTY(Config) float CrouchSpeed;
    UPROPERTY(Config) float Acceleration;
    UPROPERTY(Config) float Braking;
    UPROPERTY(Config) float JumpSpeed;
    UPROPERTY(Config) float EyeHeight;
    UPROPERTY(Config) float LowEyeHeight;
    UPROPERTY(Config) float FieldOfView;
    UPROPERTY(Config) float MouseSensitivity;
    UPROPERTY(Config) float OpeningPitch;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> Blade;
    UPROPERTY() TObjectPtr<class USplineMeshComponent> Bow;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Nocked;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Strings;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> BowHand;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> DrawHand;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> LeftSleeve;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> RightSleeve;
    static constexpr float NockDuration=.84f;
    FVector ReleaseAnchor=FVector::ZeroVector;
    float BowLift=0, FollowThrough=0, BowPace=0;
    bool bOwnBow=false, bBowActive=false, bPulling=false;
    float Tension=0, Reload=0;
    void CreateBow();
    void EquipBow(bool Active);
    void UpdateBow(float Dt);
    void Loose();
    void TakeWeapon();
    void UpdateSword(float Dt);
    static constexpr float SwingDuration=1.02f;
    float SwingTime=SwingDuration;
    float DrawTime=0;
    float Stride=0;
    float CurrentHeight = 0;
};
