#include "WaterField.h"
#include "Engine/Texture2D.h"
#include "RHITypes.h"

FWaterField::FWaterField()
{
    Height.SetNumZeroed(NX*NY);
    LastHeight.SetNumZeroed(NX*NY);
    Ripple.SetNumZeroed(N*N);
    Previous.SetNumZeroed(N*N);
}

UTexture2D* FWaterField::MakeTexture(int W,int H)
{
    UTexture2D* Texture=UTexture2D::CreateTransient(W,H,PF_R32_FLOAT);
    Texture->SRGB=false;
    Texture->Filter=TF_Bilinear;
    Texture->NeverStream=true;
    Texture->UpdateResource();
    return Texture;
}

static void SendField(UTexture2D* Texture,const TArray<float>& Values,int W,int H)
{
    auto* Region=new FUpdateTextureRegion2D(0,0,0,0,W,H);
    auto* Data=static_cast<uint8*>(FMemory::Malloc(Values.Num()*sizeof(float)));
    FMemory::Memcpy(Data,Values.GetData(),Values.Num()*sizeof(float));
    Texture->UpdateTextureRegions(0,1,Region,W*sizeof(float),sizeof(float),Data,
        [](uint8* Bytes,const FUpdateTextureRegion2D* Rect){ FMemory::Free(Bytes); delete Rect; });
}

void FWaterField::Upload(UTexture2D* Ocean,UTexture2D* WakeMap)
{
    SendField(Ocean,Height,NX,NY);
    if (ActiveTime>0 || !bUploadedWake) SendField(WakeMap,Ripple,N,N);
    bUploadedWake=true;
}

// A travelling, asymmetric long wave with directionally spread gravity waves.
// Integer cross-shore harmonics keep the lateral seam continuous.
void FWaterField::Generate(float Level,float High,float Front,float Peak,float Clock,float Swell)
{
    Swap(Height,LastHeight);
    struct FBand { float Wavelength, Amplitude; int32 Lateral; };
    constexpr FBand Bands[]={{211,1.27f,4},{137,.82f,-9},{93,.63f,15},{68,.39f,-6},{49,.24f,23},{36,.16f,-28}};
    float SinX[6][NX], CosX[6][NX];
    for (int j=0;j<6;j++)
    {
        const float k=2*PI/Bands[j].Wavelength;
        const float ky=2*PI*Bands[j].Lateral/(NY*DY);
        const float omega=FMath::Sqrt(9.81f*FMath::Sqrt(k*k+ky*ky));
        for (int i=0;i<NX;i++)
            FMath::SinCos(&SinX[j][i],&CosX[j][i],k*i*DX+omega*Clock);
    }
    for (int row=0;row<NY;row++)
    {
        const float a=2*PI*row/NY;
        float sy[6],cy[6];
        for (int j=0;j<6;j++)
        {
            FMath::SinCos(&sy[j],&cy[j],a*Bands[j].Lateral);
            sy[j]*=Bands[j].Amplitude; cy[j]*=Bands[j].Amplitude;
        }
        const float axis=Front+157*FMath::Sin(a+.14f)+42*FMath::Sin(3*a-Clock*.067f)+8*FMath::Sin(8*a+Clock*.17f);
        const float lift=Peak*(.894f+.108f*FMath::Cos(2*a-Clock*.093f)+.043f*FMath::Sin(5*a+.19f*Clock)+.009f*FMath::Sin(17*a-Clock*.21f));
        const float width=189+32*FMath::Sin(3*a+.13f*Clock);
        const float leadOffset=345+42*FMath::Sin(a*4+Clock*.16f);
        for (int i=0;i<NX;i++)
        {
            const float x=i*DX,d=x-axis;
            const float offshore=FMath::SmoothStep(30.f,133.f,x);
            // Sharpen the lip and spread out the shoulders and preceding swell.
            const float r=d/(d<0 ? width : 424.f);
            const float main=1.f/FMath::Square(1+r*r);
            const float lead=(d+leadOffset)/115;
            const float packet=main+.032f/FMath::Square(1+lead*lead);
            const float base=FMath::Lerp(Level,High,FMath::SmoothStep(-408.f,0.f,d));
            float wind=0;
            for (int j=0;j<6;j++) wind+=SinX[j][i]*cy[j]+CosX[j][i]*sy[j];
            const float energy=FMath::Min(1.f,Peak/55)*main;
            Height[row*NX+i]=base+offshore*lift*packet+
                Swell*wind*(.14f+offshore*(.54f+3.05f*energy));
        }
    }
}

static float Bilerp(const TArray<float>& Grid,int W,int H,float U,float V)
{
    const int X=FMath::FloorToInt(U),Y=FMath::FloorToInt(V);
    const int A=(Y%H+H)%H*W+X,B=((Y+1)%H+H)%H*W+X;
    return FMath::BiLerp(Grid[A],Grid[A+1],Grid[B],Grid[B+1],U-X,V-Y);
}

float FWaterField::Wake(float X,float Y) const
{
    const float U=X/Cell-Origin.X, V=Y/Cell-Origin.Y;
    return ActiveTime>0 && U>=1 && V>=1 && U<N-2 && V<N-2 ? Bilerp(Ripple,N,N,U,V) : 0;
}

float FWaterField::Sample(float X,float Y) const
{
    return Bilerp(Height,NX,NY,FMath::Clamp(X/DX,0.f,NX-1.001f),Y/DY)+Wake(X,Y);
}

float FWaterField::RiseRate(float X,float Y,float Dt) const
{
    if (Dt<=0) return 0;
    const float U=FMath::Clamp(X/DX,0.f,NX-1.001f);
    return (Bilerp(Height,NX,NY,U,Y/DY)-Bilerp(LastHeight,NX,NY,U,Y/DY))/Dt;
}

// Signed displacement impulse, with a compensating ring to conserve volume.
void FWaterField::Disturb(FVector2D P,float Strength)
{
    const int X=FMath::RoundToInt(P.X/Cell)-Origin.X,Y=FMath::RoundToInt(P.Y/Cell)-Origin.Y;
    if (X<4 || Y<4 || X>=N-4 || Y>=N-4 || FMath::Abs(Strength)<.00001f) return;
    ActiveTime=6;
    const int i=Y*N+X;
    Previous[i]+=Strength;
    for (int offset : {-N,N,-1,1}) Previous[i+offset]-=Strength*.25f;
}

void FWaterField::Step(float Dt,FVector2D Center)
{
    FIntPoint Start(FMath::RoundToInt(Center.X/Cell)-N/2,FMath::RoundToInt(Center.Y/Cell)-N/2);
    FIntPoint Delta=Start-Origin;
    if (FMath::Abs(Delta.X)>8 || FMath::Abs(Delta.Y)>8)
    {
        if (ActiveTime>0)
            for (TArray<float>* Grid : {&Ripple,&Previous})
            {
                TArray<float> Old=*Grid;
                Grid->Init(0,N*N);
                for (int y=1;y<N-1;y++)
                    for (int x=1;x<N-1;x++)
                        if (x+Delta.X>0 && x+Delta.X<N-1 && y+Delta.Y>0 && y+Delta.Y<N-1)
                            (*Grid)[y*N+x]=Old[(y+Delta.Y)*N+x+Delta.X];
            }
        Origin=Start;
    }
    if (ActiveTime<=0) return;
    ActiveTime-=Dt;
    if (ActiveTime<=0)
    {
        Previous.Init(0,N*N); Ripple.Init(0,N*N); bUploadedWake=false;
        return;
    }
    // Fixed-step damped wave equation, c=4.5 m/s, Courant number 0.2.
    Remaining+=FMath::Min(Dt,.1f);
    while (Remaining>=1.f/60)
    {
        Remaining-=1.f/60;
        for (int y=1;y<N-1;y++)
            for (int x=1;x<N-1;x++)
            {
                const int i=y*N+x;
                const float lap=Ripple[i-1]+Ripple[i+1]+Ripple[i-N]+Ripple[i+N]-4*Ripple[i];
                const int edge=FMath::Min(FMath::Min(x,N-1-x),FMath::Min(y,N-1-y));
                const float damp=.989f-.2f*FMath::Max(0.f,1.f-edge*.1f);
                Previous[i]=Ripple[i]+damp*(Ripple[i]-Previous[i])+.04f*lap;
            }
        Swap(Previous,Ripple);
    }
}
