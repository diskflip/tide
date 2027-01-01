#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "TideCharacter.generated.h"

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
    float CurrentHeight = 0;
};
