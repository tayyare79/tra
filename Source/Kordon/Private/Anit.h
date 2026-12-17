#pragma once
#include "CoreMinimal.h"

namespace Anit
{
 inline const FVector Merkez(1200,-40900,9);
 constexpr double X=313, Y=205, H=858;
 // Distance is measured from the broad bottom course, in centimetres.
 inline bool Yakin(FVector P,double Pay)
 {
  // Retain the web quiet zones around the mosque and flag too.
  if((FMath::Abs(P.X+1500)<540+Pay && FMath::Abs(P.Y+60100)<603+Pay)
    || (FMath::Abs(P.X-2700)<73+Pay && FMath::Abs(P.Y+28200)<73+Pay))return true;
  const FVector D=(P-Merkez).GetAbs();
  if(D.Y>Y+Pay || D.X>X+Pay)return false;
  return FMath::Square(FMath::Max(0.,D.X-X))+FMath::Square(FMath::Max(0.,D.Y-Y))<=Pay*Pay;
 }
 inline void Disari(FVector& P,double Pay)
 {
  const FVector D=P-Merkez;
  const double A=X+Pay-FMath::Abs(D.X), B=Y+Pay-FMath::Abs(D.Y);
  if(A<=0 || B<=0)return;
  if(A<B)P.X+=D.X<0?-A:A;
  else P.Y+=D.Y<0?-B:B;
 }
}
