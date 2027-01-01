#pragma once

#include "CoreMinimal.h"

// Metres, seconds. Both the material and gameplay sample these same grids.
struct FWaterField
{
    static constexpr int NX=512, NY=512, N=192;
    static constexpr float DX=6, DY=5, Cell=.375f;
    // Keep six-metre samples on the playable shelf. Offshore, spend each
    // remaining column on 24 metres of open ocean (also used in Bore.hlsl).
    static float ColumnX(int i) { return i<=300 ? i*DX : 1800.f+(i-300)*24.f; }
    static float Column(float x) { return FMath::Clamp(x<=1800 ? x/DX : 300+(x-1800)/24,0.f,NX-1.001f); }
    TArray<float> Height, LastHeight, Ripple, Previous;
    FIntPoint Origin = FIntPoint::ZeroValue;
    float Remaining=0, ActiveTime=0;
    bool bUploadedWake=false;

    FWaterField();
    void Generate(float Level, float High, float Front, float Peak, float Clock, float Swell);
    void Step(float Dt, FVector2D Center);
    void Disturb(FVector2D P, float Strength);
    float Sample(float X,float Y) const;
    float RiseRate(float X,float Y,float Dt) const;
    float Wake(float X,float Y) const;
    void Upload(UTexture2D* Ocean, UTexture2D* WakeMap);
    static UTexture2D* MakeTexture(int W,int H);
};
