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
    void TakeSword();
    void UpdateSword(float Dt);
    static constexpr float SwingDuration=1.02f;
    float SwingTime=SwingDuration;
    float DrawTime=0;
    float Stride=0;
    bool bSeated = true;
    float CurrentHeight = 0;
};
