#pragma once
#include "CoreMinimal.h"

namespace SehirAyar
{
 // Centimetres, seconds and linear amplitude after the common mono import.
 constexpr float Ugultu=.122f, Trafik=.223f, Meydan=1.19f, Cim=.78f, Dalga=.22f, AcikDeniz=1.24f;
 constexpr float ReplikDb=-1.8f, KisSure=.14f, AcSure=.62f, RuzgarHz=6200;
 constexpr float Genislik=27000, Derinlik=11000, Yayilim=14500;
 constexpr float HatY[]={4500,-18500,-41900,-65600};
 constexpr float Liman=.060f, LimanMenzil=85000;
 constexpr float Rolanti=.345f, IskeleMenzil=14900, Seyir=.115f, SeyirMenzil=68000;
 constexpr float Duduk=.235f, DudukMenzil=72000, KonakDuduk=.51f, KonakMenzil=20800;
 constexpr double Devir=440., Acik=41000, En=11500, Boy=48000;
 struct FOlay { const TCHAR* Ad; float Min,Max,Pay,Ses,Menzil; };
 // Leave headroom for events already on air. The horn gets first priority
 // after the longest clip (8s), the other events may wait behind it.
 constexpr FOlay Olaylar[]={
  {TEXT("uzak_korna"),15,40,9,.185f,24200},
  {TEXT("otobus_gecis"),20,60,14,.24f,13700},
  {TEXT("motosiklet_gecis"),20,60,19,.175f,13700},
  {TEXT("uzak_siren"),90,180,19,.115f,53500}
 };
 constexpr float Ara=.33f;
}
