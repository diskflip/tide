#pragma once

#include "CoreMinimal.h"

namespace Tide
{
    inline float ValleyCentre(float d)
    {
        return 95+78*FMath::Sin((d-320)*.0065f)+36*FMath::Sin((d-320)*.012f);
    }

    // Metres from the gate. Curving beds of three valleys meet at the first
    // clearing. The low country remains above the exposed tide line.
    inline float Highlands(float d,float y,float shelf)
    {
        const float radius=FMath::Sqrt(d*d+y*y);
        if (radius<278) return shelf;
        const float edge=FMath::Max(FMath::Abs(d)/2650,FMath::Abs(y)/2340);
        if (edge>=1) return -128.f;
        auto noise=[](float x,float y,float period)
        {
            return FMath::PerlinNoise2D(FVector2D((x+741)/period,(y-291)/period));
        };
        const float broad=noise(d,y,465);
        const float folds=noise(d,y,182);
        const float detail=noise(d,y,53);
        const float u=d+115*broad+32*detail;
        const float v=y+115*noise(y,d,386)+27*folds;
        // Asymmetric ridgelines. The farther crests are hidden by the foothills.
        auto ridge=[=](float x,float cy,float width,float depth,float height,float tilt)
        {
            const float along=(u-x)/width;
            const float across=(v-cy-tilt*(u-x))/depth;
            const float q=along*along+across*across;
            return height*FMath::Square(FMath::Max(0.f,1.f-q));
        };
        float peaks=FMath::Max3(ridge(1060,-622,960,354,405,-.42f),
            ridge(1050,698,835,395,354,.34f),ridge(1850,209,690,530,270,-.67f));
        peaks=FMath::Max3(peaks,ridge(220,-1480,1050,619,297,.31f),ridge(-84,1410,1250,580,391,-.31f));
        peaks=FMath::Max3(peaks,ridge(-1140,-465,790,460,350,.75f),ridge(-1720,667,784,650,243,-.5f));
        peaks=FMath::Max3(peaks,ridge(1780,-1560,723,408,375,.48f),ridge(1570,1650,923,455,455,-.53f));
        float rock=0, amplitude=1;
        for (float period : {290.f,142.f,67.f,31.f,15.f})
        {
            rock+=amplitude*(.32f-FMath::Abs(noise(u,v,period)));
            amplitude*=.52f;
        }
        const float rolling=36+65*broad+44*folds+10*detail;
        float z=-47+rolling+peaks*(.81f+.39f*rock)+32*rock;
        // A narrow cleft below the western ridge and a wandering sea loch
        // to the east, with sloped exits at both ends.
        const float fault=FMath::Abs(y+219+.28f*d+64*FMath::Sin(d*.009f)+16*detail);
        const float loch=FMath::Abs(y-770+280*FMath::Sin(d*.0046f)+42*folds);
        z-=FMath::SmoothStep(410.f,784.f,d)*(1-FMath::SmoothStep(1330.f,1770.f,d))
            *(1-FMath::SmoothStep(10.f,99.f,fault))*FMath::Min(248.f,FMath::Max(0.f,z+86));
        z=FMath::Lerp(z,-83+12*folds,(1-FMath::SmoothStep(39.f,172.f,loch))
            *FMath::SmoothStep(-1050.f,-410.f,d)*(1-FMath::SmoothStep(530.f,926.f,d)));

        // Keep a walkable winding floor through the interior. Cross the side
        // valleys at high saddles rather than cutting straight through the peaks.
        const float centre=ValleyCentre(d);
        const float valleyFloor=-37+42*FMath::SmoothStep(430.f,935.f,d)+11*FMath::Sin(d*.008f);
        const float main=FMath::Abs(y-centre);
        const float shoulder=1-FMath::SmoothStep(21.f,193.f,main);
        const float spur=FMath::Abs(d-1310-165*FMath::Sin(y*.0048f));
        const float pass=1-FMath::SmoothStep(25.f,245.f,spur);
        const float saddle=FMath::SmoothStep(140.f,1000.f,FMath::Abs(y))*86;
        z=FMath::Lerp(z,valleyFloor+saddle+3*detail,pass);
        z=FMath::Lerp(z,valleyFloor+3*detail,shoulder*FMath::SmoothStep(290.f,428.f,d));
        // Blend into the landing and the low sea stacks without covering the
        // central route with water or moving the stag's footing.
        const float mask=FMath::SmoothStep(278.f,485.f,radius)
            *FMath::SmoothStep(105.f,165.f,FVector2f(d-320,y-100).Size());
        const float coastal=FMath::Lerp(z,-128.f,FMath::SmoothStep(.82f,1.f,edge));
        const float bed=FMath::Lerp(shelf,coastal,mask);
        // Ramp gently out of the clearing, before the first steep rock shelf.
        const float ramp=FMath::SmoothStep(365.f,392.f,d)*(1-FMath::SmoothStep(480.f,540.f,d))
            *(1-FMath::SmoothStep(9.f,48.f,main));
        const float grade=FMath::Lerp(-54.f,valleyFloor,FMath::SmoothStep(380.f,465.f,d));
        return FMath::Lerp(bed,grade,ramp);
    }
}
