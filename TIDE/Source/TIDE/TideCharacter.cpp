#include "TideCharacter.h"
#include "TideKeep.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Components/StaticMeshComponent.h"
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
    HUDClass=ATideNotice::StaticClass();
    DefaultPawnClass = ATideCharacter::StaticClass();
}

void ATideNotice::DrawHUD()
{
    const float Age=GetWorld()->GetTimeSeconds()-EquippedAt;
    if (!Canvas || Age>=2.45f) return;
    const float Alpha=FMath::SmoothStep(0.f,.16f,Age)*(1-FMath::SmoothStep(1.72f,2.45f,Age));
    const float Scale=FMath::Max(.74f,Canvas->SizeY/1080.f);
    const float X=Canvas->SizeX*.043f, Y=Canvas->SizeY*.088f+6*Scale*(1-Alpha);
    const FLinearColor Gold(.91,.66,.29,Alpha);
    for (float Side : {-1.f,1.f})
    {
        DrawLine(X,Y-8*Scale,X+Side*5*Scale,Y,Gold,2*Scale);
        DrawLine(X,Y+8*Scale,X+Side*5*Scale,Y,Gold,2*Scale);
    }
    const FString Message=TEXT("Arming sword equipped");
    DrawText(Message,FLinearColor(0,0,0,Alpha*.86f),X+20*Scale,Y-10*Scale,GEngine->GetLargeFont(),Scale);
    DrawText(Message,FLinearColor(1,.94,.81,Alpha),X+19*Scale,Y-12*Scale,GEngine->GetLargeFont(),Scale);
}

ATideCharacter::ATideCharacter()
{
    GetCapsuleComponent()->InitCapsuleSize(34, 90);
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    Camera->SetupAttachment(GetCapsuleComponent());
    Camera->bUsePawnControlRotation = true;
    Camera->SetEnableFirstPersonScale(true);
    Camera->SetFirstPersonScale(.28f);
    Blade=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Drawn sword"));
    Blade->SetupAttachment(Camera);
    Blade->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Blade->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
    Blade->SetCastShadow(false);
    CreateBow();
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
    // Keep the blade framing independent of the world FOV.
    Camera->SetEnableFirstPersonFieldOfView(true);
    Camera->SetFirstPersonFieldOfView(96.f);
    Camera->SetRelativeLocation(FVector(0, 0, CurrentHeight - GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
}

void ATideCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bBowActive) UpdateBow(DeltaSeconds);
    else if (Blade->GetStaticMesh()) UpdateSword(DeltaSeconds);
    // Interpolate from the feet so capsule resizing never snaps the view.
    CurrentHeight = FMath::FInterpTo(CurrentHeight, bIsCrouched ? LowEyeHeight : EyeHeight, DeltaSeconds, 6.f);
    Camera->SetRelativeLocation(FVector(0, 0, CurrentHeight - GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
}

void ATideCharacter::UpdateSword(float Dt)
{
    DrawTime=FMath::Min(1.f,DrawTime+Dt/.52f);
    const float Lift=FMath::SmoothStep(0.f,1.f,DrawTime);
    const float Speed=FMath::Min(1.f,float(GetVelocity().Size2D()/SprintSpeed));
    Stride+=Dt*Speed*12;
    const float Sway=FMath::Sin(Stride)*Speed;
    const float Rise=FMath::Sin(GetWorld()->GetTimeSeconds()*1.7f)*.33f+Sway;

    // Camera-space grip in cm, then blade pitch, yaw and roll. Keep the
    // wrist on the same side of the blade during the draw and the cut.
    struct FKeyPose { float Time; FVector Grip, Angles; };
    static const FKeyPose Keys[]={
        {0,    {43, 26,-33}, { 47,  4,-73}},
        {.12f, {35, 35,-30}, { 54, 31,-65}},
        {.22f, {25, 46,-24}, { 47, 64,-52}}, // draw behind the right edge
        {.27f, {30, 45,-23}, { 46, 67,-46}},
        {.32f, {49, 30,-32}, { 45, 43,-39}}, // grip moves first
        {.37f, {65,  3,-41}, { 28, -3,-35}},
        {.41f, {62,-19,-38}, { -2,-41,-36}},
        {.46f, {51,-32,-35}, {-19,-58,-42}}, // carry through, then brake
        {.51f, {48,-30,-35}, {-16,-55,-45}},
        {.59f, {46,-24,-36}, {-18,-50,-47}},
        {.70f, {38, -1,-39}, { -8,-26,-59}},
        {.82f, {39, 21,-37}, { 22,  1,-71}},
        {.94f, {43, 26,-33}, { 48,  4,-73}},
        {SwingDuration, {43, 26,-33}, { 47,  4,-73}}
    };
    constexpr int Last=UE_ARRAY_COUNT(Keys)-1;
    SwingTime=FMath::Min(Keys[Last].Time,SwingTime+Dt);
    FVector Grip=Keys[0].Grip, Angles=Keys[0].Angles;
    if (SwingTime<Keys[Last].Time)
    {
        int I=0;
        while (SwingTime>Keys[I+1].Time) ++I;
        const float Span=Keys[I+1].Time-Keys[I].Time;
        const float T=(SwingTime-Keys[I].Time)/Span;
        // Shared time-weighted tangents carry momentum through each pose.
        auto Sample=[=](FVector FKeyPose::*Field)
        {
            auto Velocity=[Field](int J) -> FVector
            {
                if (J==0 || J==Last) return FVector::ZeroVector;
                return (Keys[J+1].*Field-Keys[J-1].*Field)/(Keys[J+1].Time-Keys[J-1].Time);
            };
            return FMath::CubicInterp(Keys[I].*Field,Velocity(I)*Span,
                Keys[I+1].*Field,Velocity(I+1)*Span,T);
        };
        Grip=Sample(&FKeyPose::Grip);
        Angles=Sample(&FKeyPose::Angles);
    }
    Grip+=FVector(0,3.f+Sway,Rise-32*(1-Lift));
    FQuat Pose=FRotator(FMath::Lerp(-18.,Angles.X,double(Lift)),Angles.Y,Angles.Z).Quaternion();
    Pose=FRotator(Rise-6*Speed,Sway,0).Quaternion()*Pose;
    Blade->SetRelativeLocationAndRotation(Grip+Pose.GetAxisX()*8,Pose);
}

void ATideCharacter::CalcCamera(float Dt,FMinimalViewInfo& View)
{
    Super::CalcCamera(Dt,View);
    if (bBowActive) View.PerspectiveNearClipPlane=1.6f;
    if (SwingTime>=.72f) return;
    // Follow the shoulder, then settle after the wrist brakes. Keep mouse aim intact.
    auto Pulse=[this](float Begin,float Peak,float End)
    {
        return FMath::SmoothStep(Begin,Peak,SwingTime)*(1-FMath::SmoothStep(Peak,End,SwingTime));
    };
    const float Load=Pulse(0,.24f,.37f);
    const float Drive=Pulse(.32f,.435f,.64f);
    const float Kick=Pulse(.42f,.48f,.55f);
    View.Rotation.Pitch+=.32f*Load-1.16f*Drive+.55f*Kick;
    View.Rotation.Yaw+=.65f*Load-1.35f*Drive;
    View.Rotation.Roll+=.46f*Load-.86f*Drive+.22f*Pulse(.51f,.59f,.72f);
}

void ATideCharacter::TakeWeapon()
{
    if (SwingTime<SwingDuration || bPulling) return;
    FHitResult Hit;
    const FVector Start=Camera->GetComponentLocation();
    const FVector End=Start+Camera->GetForwardVector()*205;
    FCollisionQueryParams Query(NAME_None,true,this);
    if (!bOwnBow && GetWorld()->SweepSingleByChannel(Hit,Start,End,FQuat::Identity,
        ECC_Visibility,FCollisionShape::MakeSphere(10),Query) && Hit.GetActor() && Hit.GetActor()->ActorHasTag(TEXT("BowKit")))
    {
        Hit.GetActor()->SetActorEnableCollision(false);
        Hit.GetActor()->SetActorHiddenInGame(true);
        bOwnBow=true;
        EquipBow(true);
        return;
    }
    if (Blade->GetStaticMesh()) return;
    // A small sweep keeps a thin blade selectable without a reticle.

    if (!GetWorld()->SweepSingleByObjectType(Hit,Start,End,FQuat::Identity,
        FCollisionObjectQueryParams(ECC_WorldDynamic),FCollisionShape::MakeSphere(9),Query)) return;
    auto* Keep=Cast<ATideKeep>(Hit.GetActor());
    if (!Keep || Hit.GetComponent()!=Keep->GetSword()) return;
    auto* Pickup=Keep->GetSword();
    // Check occlusion with a ray so the table lip cannot catch the broad sweep.
    FHitResult Block;
    if (GetWorld()->LineTraceSingleByChannel(Block,Start,Hit.ImpactPoint,ECC_Visibility,Query)
        && Block.GetComponent()!=Pickup) return;
    Pickup->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Pickup->SetVisibility(false);
    EquipBow(false);
    Blade->SetStaticMesh(Pickup->GetStaticMesh());
    Blade->SetRelativeLocation(FVector(48,27,-74));
    if (auto* PC=Cast<APlayerController>(GetController()))
        if (auto* Notice=Cast<ATideNotice>(PC->GetHUD())) Notice->ShowSword();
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
    Keys->BindActionValueLambda(Map(EKeys::E), ETriggerEvent::Started,
        [this](const FInputActionValue&) { TakeWeapon(); });
    Keys->BindActionValueLambda(Map(EKeys::Q),ETriggerEvent::Started,[this](const FInputActionValue&)
    {
        if (bOwnBow && Blade->GetStaticMesh() && SwingTime>=SwingDuration) EquipBow(!bBowActive);
    });
    auto* Attack=Map(EKeys::LeftMouseButton);
    Keys->BindActionValueLambda(Attack,ETriggerEvent::Completed,[this](const FInputActionValue&){ Loose(); });
    Keys->BindActionValueLambda(Attack, ETriggerEvent::Started,
        [this](const FInputActionValue&)
        {
            if (bBowActive) { bPulling=Reload<=0; return; }
            if (Blade->GetStaticMesh() && DrawTime>=1 && SwingTime>=SwingDuration) SwingTime=0;
        });
    Direction(EKeys::W, FVector::ForwardVector);
    Direction(EKeys::S, -FVector::ForwardVector);
    Direction(EKeys::D, FVector::RightVector);
    Direction(EKeys::A, -FVector::RightVector);

    Keys->BindActionValueLambda(Map(EKeys::Mouse2D, EInputActionValueType::Axis2D), ETriggerEvent::Triggered,
        [this](const FInputActionValue& Value)
        {
            FVector2D Delta = Value.Get<FVector2D>() * MouseSensitivity;
            AddControllerYawInput(Delta.X);
            AddControllerPitchInput(Delta.Y);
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
