#include "TideCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputMappingContext.h"
#include "Kismet/KismetSystemLibrary.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, TIDE, "TIDE");

ATideGameMode::ATideGameMode()
{
    DefaultPawnClass = ATideCharacter::StaticClass();
}

ATideCharacter::ATideCharacter()
{
    GetCapsuleComponent()->InitCapsuleSize(34, 90);
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    Camera->SetupAttachment(GetCapsuleComponent());
    Camera->bUsePawnControlRotation = true;
    bUseControllerRotationYaw = true;
    auto* Movement = GetCharacterMovement();
    Movement->GetNavAgentPropertiesRef().bCanCrouch = true;
    Movement->SetCrouchedHalfHeight(59);
    Movement->AirControl = .23f;
    Movement->GroundFriction = 5;
    JumpMaxHoldTime = 0;
}

void ATideCharacter::BeginPlay()
{
    Super::BeginPlay();
    auto* Movement = GetCharacterMovement();
    Movement->MaxWalkSpeed = WalkSpeed;
    Movement->MaxWalkSpeedCrouched = CrouchSpeed;
    Movement->MaxAcceleration = Acceleration;
    Movement->BrakingDecelerationWalking = Braking;
    Movement->JumpZVelocity = JumpSpeed;
    CurrentHeight = EyeHeight;
    Camera->SetFieldOfView(FieldOfView);
    Camera->SetRelativeLocation(FVector(0, 0, EyeHeight - GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
}

void ATideCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    // Interpolate from the feet so capsule resizing never snaps the view.
    CurrentHeight = FMath::FInterpTo(CurrentHeight, bIsCrouched ? LowEyeHeight : EyeHeight, DeltaSeconds, 13.f);
    Camera->SetRelativeLocation(FVector(0, 0, CurrentHeight - GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
}

void ATideCharacter::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    auto* PC = CastChecked<APlayerController>(GetController());
    auto* Local = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
    auto* Keys = CastChecked<UEnhancedInputComponent>(Input);
    if (Bindings) Local->RemoveMappingContext(Bindings);
    Bindings = NewObject<UInputMappingContext>(this);
    auto Map = [this](FKey Key, EInputActionValueType Type = EInputActionValueType::Boolean)
    {
        auto* Action = NewObject<UInputAction>(Bindings);
        Action->ValueType = Type;
        Bindings->MapKey(Action, Key);
        return Action;
    };

    auto Direction = [&](FKey Key, FVector Axis)
    {
        Keys->BindActionValueLambda(Map(Key), ETriggerEvent::Triggered, [this, Axis](const FInputActionValue&)
        {
            AddMovementInput(GetActorQuat().RotateVector(Axis));
        });
    };
    Direction(EKeys::W, FVector::ForwardVector);
    Direction(EKeys::S, -FVector::ForwardVector);
    Direction(EKeys::D, FVector::RightVector);
    Direction(EKeys::A, -FVector::RightVector);

    Keys->BindActionValueLambda(Map(EKeys::Mouse2D, EInputActionValueType::Axis2D), ETriggerEvent::Triggered,
        [this](const FInputActionValue& Value)
        {
            FVector2D Delta = Value.Get<FVector2D>() * MouseSensitivity;
            AddControllerYawInput(Delta.X);
            AddControllerPitchInput(-Delta.Y);
        });

    auto Hold = [&](FKey Key, auto Callback)
    {
        auto* Action = Map(Key);
        Keys->BindActionValueLambda(Action, ETriggerEvent::Started, Callback);
        Keys->BindActionValueLambda(Action, ETriggerEvent::Completed, Callback);
    };
    Hold(EKeys::LeftShift, [this](const FInputActionValue& V)
    {
        GetCharacterMovement()->MaxWalkSpeed = V.Get<bool>() ? SprintSpeed : WalkSpeed;
    });
    Hold(EKeys::SpaceBar, [this](const FInputActionValue& V) { if (V.Get<bool>()) Jump(); else StopJumping(); });
    Hold(EKeys::LeftControl, [this](const FInputActionValue& V) { if (V.Get<bool>()) Crouch(); else UnCrouch(); });
    Keys->BindActionValueLambda(Map(EKeys::Escape), ETriggerEvent::Started, [this, PC](const FInputActionValue&)
    {
        if (GetWorld()->WorldType == EWorldType::Game)
            UKismetSystemLibrary::QuitGame(this, PC, EQuitPreference::Quit, false);
    });
    Local->AddMappingContext(Bindings, 0);
    PC->SetControlRotation(FRotator(OpeningPitch, GetActorRotation().Yaw, 0));
}
