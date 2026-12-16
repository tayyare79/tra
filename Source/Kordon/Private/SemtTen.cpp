#include "SemtTen.h"

void USemtTen::Gecis(bool Yeni,bool Kaciyor,int Klip,float Dt)
{
 const bool Cikis=Kaciyordu && !Kaciyor;
 const bool Degisti=Klip!=SonKlip && (Klip==1 || SonKlip==1 || Kaciyor);
 if(Yeni)Onceki.Reset();
 else if(Cikis || (Degisti && Onceki.IsEmpty()))
 {
  // Capture the last displayed pose before SetPosition changes the sequence.
  Onceki.Reset();
  Onceki.Append(GetComponentSpaceTransforms());
  Sure=Cikis?.36f:.14f;
  Zaman=0;
 }
 Kaciyordu=Kaciyor;
 SonKlip=Klip;
 Zaman+=Dt;
 if(Zaman>=Sure)Onceki.Reset();
}

void USemtTen::FinalizeBoneTransform()
{
 if(GetSkeletalMeshAsset() && !IsSimulatingPhysics("pelvis") && !GetEditableComponentSpaceTransforms().IsEmpty())
 {
  auto& T=GetEditableComponentSpaceTransforms();
  const int Kafa=GetBoneIndex("head"),Bel=GetBoneIndex("pelvis");
  if(T.IsValidIndex(Kafa) && T.IsValidIndex(Bel))
  {
   if(Suruyor || Egim>.001f)
   {
    const FVector Offset=Suruyor?FVector(0,0,42):FVector(0,0,-32*Egim);
    const FVector Merkez=T[Bel].GetLocation();
    FQuat One=FRotator(Suruyor?-13.f:-25.f*Egim,0,0).Quaternion();
    for(int I=0;I<T.Num();++I)
    {
     const bool Ust=T[I].GetLocation().Z>Merkez.Z+6;
     if(Ust)
     {
      T[I].SetLocation(Merkez+One.RotateVector(T[I].GetLocation()-Merkez));
      T[I].SetRotation(One*T[I].GetRotation());
     }
     if(Ust || I==Bel || Suruyor || T[I].GetLocation().Z>65)T[I].AddToTranslation(Offset);
    }
   }
   auto& Bas=T[Kafa];
   Bas.SetRotation(FRotator(Egil,Bak,0).Quaternion()*Bas.GetRotation());
   // Two-bone reach preserves the measured lengths, also for short and tall rigs.
   auto Uzan=[&](int A,int B,int C,FVector Hedef,FVector Dir,double K)
   {
    if(K<.001 || !T.IsValidIndex(A) || !T.IsValidIndex(B) || !T.IsValidIndex(C))return;
    const FVector O=T[A].GetLocation(),V=T[B].GetLocation(),P=T[C].GetLocation();
    const double R=(V-O).Size(),L=(P-V).Size();
    if(R<2 || L<2)return;
    const FVector H=FMath::Lerp(P,Hedef,K)-O;
    const double D=FMath::Clamp(H.Size(),FMath::Abs(R-L)+.5,R+L-.1);
    const FVector U=H.GetSafeNormal(),N=(Dir-U*(Dir|U)).GetSafeNormal();
    const double X=(R*R-L*L+D*D)/(2*D);
    const FVector E=O+U*X+N*FMath::Sqrt(FMath::Max(0.,R*R-X*X)),F=O+U*D;
    T[A].SetRotation(FQuat::FindBetweenVectors(V-O,E-O)*T[A].GetRotation());
    T[B].SetRotation(FQuat::FindBetweenVectors(P-V,F-E)*T[B].GetRotation());
    T[B].SetLocation(E);T[C].SetLocation(F);
   };
   auto Sol=[&](FVector H,double K){Uzan(GetBoneIndex("upperarm_l"),GetBoneIndex("lowerarm_l"),GetBoneIndex("hand_l"),H,{0,-.5,-1},K);};
   auto Sag=[&](FVector H,double K){Uzan(GetBoneIndex("upperarm_r"),GetBoneIndex("lowerarm_r"),GetBoneIndex("hand_r"),H,{0,.5,-1},K);};
   if(Suruyor)
   {
    Sol({40,-26,102},1);Sag({40,26,102},1);
    for(int S:{-1,1})
    {
     const FVector F(10.6+S*15.6*FMath::Cos(Pedal),S*15.,39+S*15.6*FMath::Sin(Pedal));
     Uzan(GetBoneIndex(S<0?"thigh_l":"thigh_r"),GetBoneIndex(S<0?"calf_l":"calf_r"),
       GetBoneIndex(S<0?"foot_l":"foot_r"),F,{1,S*.11,0},1);
    }
   }
   else if(Balik)
   {
    Sol({41,-6,112+Selam*6},1);Sag({24,6,100+Selam*6},1);
   }
   else if(Korun>0)
   {
    Sol({25,-19,142},Korun);
    Sag({6,22,89},Korun);
   }
   else if(Yolcu)Sag({-12,32,90},1);
   else
   {
    if(Yudum>0)Sol(Bas.GetLocation()+FVector(10,-9,-7),Yudum);
    if(Anlat>0)Sag({31,30,116+Selam*9},Anlat);
   }
   if(Onceki.Num()==T.Num())
   {
    const float Pay=FMath::SmoothStep(0.f,Sure,Zaman);
    for(int I=0;I<T.Num();++I)
    {
     const FTransform Son=T[I];
     T[I].Blend(Onceki[I],Son,Pay);
    }
   }
  }
 }
 Super::FinalizeBoneTransform();
}
