#pragma once
#include "CoreMinimal.h"

namespace Anit
{
 inline const FVector Merkez(1200,-40900,9);
 constexpr double X=313, Y=205, H=858;
 // Web map has no monument and no plinth. Keep reactions away from the mosque and flag.
 inline bool Yakin(FVector P,double Pay)
 {
  return (FMath::Abs(P.X+1500)<540+Pay && FMath::Abs(P.Y+60100)<603+Pay)
      || (FMath::Abs(P.X-2700)<73+Pay && FMath::Abs(P.Y+28200)<73+Pay);
 }
 inline void Disari(FVector&,double) {}
}
