#pragma once
#include "CoreMinimal.h"

namespace Izmir
{
struct FYol
{
 TArray<FVector> Hat;
 TArray<double> Cm;
 double Sn=0;
 void Ekle(FVector V);
 FVector Konum(double S) const;
 double Uzunluk() const {return Cm.IsEmpty()?0:Cm.Last();}
};
FVector Nokta(int Id);
FVector Durak(int Id);
FVector Bolge(int Id);
const TCHAR* Ad(FVector P);
FYol Tarif(FVector Bas,FVector Son);
FYol Deneme(int Id);
const TArray<FVector>& Harita();
bool Yaya(FVector P);
bool Iceride(FVector P);
bool Agiz(double Y);
double Kot(FVector P);
}
