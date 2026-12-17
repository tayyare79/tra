#pragma once
#include "Genis.h"
namespace Izmir::Veri
{
#include "GenisVeri.inl"
inline FVector P(const int* A,double Z=0){return FVector(A[0],A[1],Z);}
inline FVector Yon(double Derece){return FRotator(0,Derece,0).Vector();}
inline FVector Sag(FVector V){return FVector(-V.Y,V.X,0);}
}
