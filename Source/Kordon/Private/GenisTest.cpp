#include "KuryeGameMode.h"
#if PLATFORM_WASM
#include <emscripten/emscripten.h>
#endif
#include "KuryeSokak.h"
#include "KuryeMotor.h"
#include "KuryeHedef.h"
#include "GenisTablo.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
// t41: zemin kusurları ve sürüş testi rotaları (Scripts/t41_sehir.py).
namespace T41{
#include "T41Veri.inl"
}


// Use the same swept steps and balance updates as the player's motor.
bool AKuryeSokak::GecisTest(AKuryeGameMode* GM)
{
 TGuardValue<int> Para(GM->Para,GM->Para);
 TGuardValue<int> Tutar(GM->SonTutar,GM->SonTutar);
 TGuardValue<bool> Ihlal(GM->Ihlal,false);
 TGuardValue<float> Sure(GM->KuralSuresi,0);
 TGuardValue<FString> Mesaj(GM->KuralMesaji,FString());
 bool Ok=true;
 auto Test=[&](const TCHAR* Ad,int Beklenen)
 {
  const bool Gecti=GM->Para==Para.GetOriginalValue()-Beklenen*GM->KirmiziCezasi && GM->Ihlal==(Beklenen>0);
  UE_LOG(LogTemp,Display,TEXT("KURYE TRAFIK %s %s bakiye=%d"),Ad,Gecti?TEXT("PASS"):TEXT("FAIL"),GM->Para);
  Ok&=Gecti;
  GM->Para=Para.GetOriginalValue();GM->Ihlal=false;
 };
 auto& G=Gecitler[0];
 TGuardValue<int> Renk(G.Renk,0);
 const double Y=G.Y+310;
 auto P=[&](double D,double X){return FVector(Yol(Y-D)+X,Y-D,11);};
 auto Git=[&](FVector A,FVector B){GM->SurusAdimi(A,B);};
 Git(P(-60,0),P(40,0));Test(TEXT("kutu-icinden"),1);
 Git(P(-60,-280),P(90,-280));Test(TEXT("sol-kenar"),1);
 Git(P(-60,810),P(90,810));Test(TEXT("sag-kenar"),1);
 Git(P(-60,1000),P(310,1000));Test(TEXT("kaldirim"),1);
 Git(P(690,-430),P(540,-430));Test(TEXT("karsi-kaldirim"),1);
 Git(P(-60,1150),P(310,1150));Test(TEXT("kutu-disinda"),0);
 Git(P(310,1150),P(310,0));Test(TEXT("paralel-giris"),1);
 Git(P(-10,970),P(-1,970));Git(P(-1,970),P(-1,970));Test(TEXT("kaldirim-dur"),0);
 Git(P(-80,500),P(50,940));Test(TEXT("saga-donus"),1);
 Git(P(-30,0),P(10,0));Git(P(10,0),P(-5,0));Git(P(-5,0),P(120,0));Test(TEXT("cizgi-titreme"),1);
 Git(P(120,0),P(810,0));Git(P(810,0),P(-50,0));Test(TEXT("yeni-gecis"),1);
 G.Renk=2;
 Git(P(-30,850),P(35,850));Test(TEXT("kutu-yesil"),0);
 G.Renk=0;
 Git(P(35,850),P(310,0));Git(P(310,0),P(720,0));Test(TEXT("iceride-kirmizi"),0);
 G.Renk=1;
 Git(P(-30,-400),P(150,-400));Test(TEXT("kutu-sari"),0);

 auto& K=Kollar[0]; // one-way
 TGuardValue<int> Tek(K.Renk,0);
 const FVector Dur=K.Merkez-310*K.Yon,V=Izmir::Veri::Sag(K.Yon);
 Git(Dur+750*K.Yon,Dur-80*K.Yon);Test(TEXT("ters-yon"),0);
 Git(Dur-80*K.Yon+V*720,Dur+V*720+K.Yon*300);
 Git(Dur+V*720+K.Yon*300,Dur+K.Yon*300);Test(TEXT("kol-paralel"),1);
 Git(Dur-50*K.Yon,Dur+50*K.Yon+V*430);Test(TEXT("kol-saga-donus"),1);
 Git(K.Merkez+V*800,K.Merkez-V*800);Test(TEXT("yan-yol"),0);
 G.Gecis={};G.Yaklasti=false;
 for(auto& Durum:KavsakGecisi)Durum={};
 return Ok;
}

bool AKuryeSokak::YeniIsikTest(AKuryeGameMode* GM)
{
 const int Once=GM->Para;
 bool Ok=GecisTest(GM);
 TArray<bool> Durum;
 for(auto& K:Kollar){Durum.Add(K.Yaya);K.Yaya=false;}
 for(auto& K:Kollar)
 {
  FVector Stop=K.Merkez-K.Yon*310;
  const double T=IsikSaat;

  double Kirmizi=21-K.No*7-3+78;
  IsikSaat=Kirmizi;MahalleAkim(0,Stop);
  KavsakGecisi[K.No]={};
  int TL=GM->Para;
  const double D=DurMesafe(Stop-K.Yon*675,K.Yon,320.);
  // Use the live braking curve at 30 Hz, continue through a full stop.
  FVector Test=Stop-K.Yon*1020;
  double V=460.,Sabit=0;
  for(int I=0;I<150;I++)
  {
   double Pay=DurMesafe(Test,K.Yon,V);
   V=FMath::FInterpConstantTo(V,FMath::Clamp(Pay*1.62,0.,460.),1./30,520.);
   Test+=K.Yon*FMath::Min(V/30,FMath::Max(0.,Pay));
   Sabit=V<27.77?Sabit+1./30:0;
  }
  double Bosluk=((Stop-Test)|K.Yon)-195;
  bool Dur=K.Renk==0 && D>0 && D<675 && Sabit>=.65 && Bosluk>0 && Bosluk<150;
  YeniCizgi(Stop-K.Yon*65,Stop+K.Yon*14,GM);
  YeniCizgi(Stop+K.Yon*14,Stop+K.Yon*37,GM);
  bool Ceza=GM->Para==TL-GM->KirmiziCezasi;
  IsikSaat=Kirmizi-19+(K.Faz?10:0);MahalleAkim(0,Stop);
  KavsakGecisi[K.No]={};
  YeniCizgi(Stop-K.Yon*40,Stop+K.Yon*27,GM);
  // Continue through the junction while the crossing road is red.
  YeniCizgi(Stop+K.Yon*27,Stop+K.Yon*800,GM);
  bool Git=K.Renk==2 && GM->Para==TL-GM->KirmiziCezasi;
  IsikSaat=Kirmizi;MahalleAkim(0,Stop);
  for(int Yon:{-1,1})
  {
   KavsakGecisi[K.No]={};
   const FVector Kenar=Stop+Izmir::Veri::Sag(K.Yon)*(Yon*(K.Gen+160));
   const int Bakiye=GM->Para;
   YeniCizgi(Kenar-K.Yon*60,Kenar+K.Yon*330,GM);
   Ceza&=GM->Para==Bakiye-GM->KirmiziCezasi;
  }
  Ok&=Dur && Ceza && Git;
  UE_LOG(LogTemp,Display,TEXT("T38 ISIK no=%d kol=%d dur=%d d=%.2f tek=%d yesil=%d bekle=%.2f bosluk=%.2f"),K.No+1,K.Faz+1,Dur,D,Ceza,Git,Sabit,Bosluk);
  IsikSaat=T;
 }
 for(auto& K:Kollar){K.Yaya=Durum[&K-Kollar.GetData()];K.Yaklasti=false;KavsakGecisi[K.No]={};}
 GM->Para=Once;GM->Ihlal=false;GM->KuralSuresi=0;
 MahalleAkim(0,{0,0,0});
 UE_LOG(LogTemp,Display,TEXT("T38 ISIK %s"),Ok?TEXT("PASS"):TEXT("FAIL"));
 return Ok;
}

void AKuryeGameMode::GenisPilot(AKuryeMotor* M,float Dt)
{
 if(bOlcum && !Basladi)return;
 static int Tur=0;
 static double S=0,Bekle=0,Donuk=0,MaxD=0,Dakika=0,Hareketsiz=0,SonMetre=0;
 static Izmir::FYol Hat;
 static int Hatalar=0,Kip=-1,Ilk=0,Son=8,Ofset=0,OnceTeslim=0;
 static FName Temas=NAME_None;
 // t41: tur 8-10 zemin kusurlarının üstünden geçer. Geçilen kusurlar ve zemin sapması sayılır.
 static TSet<int> Ustunde;
 static int ZeminSapma=0;
 static double EnDusukHiz=1.e9;
 if(Kip<0)
 {
  FParse::Value(FCommandLine::Get(),TEXT("T38Ilk="),Ilk);
  FParse::Value(FCommandLine::Get(),TEXT("T38Son="),Son);
  FParse::Value(FCommandLine::Get(),TEXT("T38Faz="),Ofset);
  Tur=Ilk;Kip=0;
  if(!bOlcum)
  {
   Hatalar+=!Sokak->YeniIsikTest(this);
   // Reproduce the head start that moving traffic gets during CSV warm-up.
   int Trafik=0;
   FParse::Value(FCommandLine::Get(),TEXT("T38Trafik="),Trafik);
   for(int J=0;J<FMath::Clamp(Trafik,0,60)*75;J++)
    Sokak->MahalleAkim(1.f/75,M->GetActorLocation());
   UE_LOG(LogTemp,Display,TEXT("T38 ON AKIM sn=%d"),Trafik);
   for(int I=0;I<7;I++)
   {
    SonrakiDurak(M);
    bool Ok=Izmir::Iceride(M->GetActorLocation());
    UE_LOG(LogTemp,Display,TEXT("T38 M %d %s %s"),DurakSirasi,*M->GetActorLocation().ToString(),Ok?TEXT("PASS"):TEXT("FAIL"));
    Hatalar+=!Ok;
   }
   M->ResetToStart();
   Hatalar+=DurakSirasi!=0;
   UE_LOG(LogTemp,Display,TEXT("T38 R %s %s"),*M->GetActorLocation().ToString(),DurakSirasi==0?TEXT("PASS"):TEXT("FAIL"));
   int Cift=0,Is=0;
   for(int I=0;I<14;I++)
   {
    bool Ok=Izmir::Iceride(Izmir::Durak(I));
    Hatalar+=!Ok;
    UE_LOG(LogTemp,Display,TEXT("T38 DURAK %d %s"),I,Ok?TEXT("PASS"):TEXT("FAIL"));
    for(int J=0;J<14;J++)if(I!=J)
    {
     auto Yol=Izmir::Tarif(Izmir::Durak(I),Izmir::Durak(J));
     bool Var=Yol.Sn>0 && Yol.Uzunluk()>=FVector::Dist2D(Izmir::Durak(I),Izmir::Durak(J))-.1;
     for(double U=0;U<Yol.Uzunluk();U+=110)Var&=Izmir::Iceride(Yol.Konum(U));
     if(!Var)UE_LOG(LogTemp,Warning,TEXT("T38 BAG FAIL %d %d"),I,J);
     Cift+=Var;
     Is+=Var && I<6 && J>=6 && FVector::Dist2D(Izmir::Durak(I),Izmir::Durak(J))>6000;
    }
   }
   Hatalar+=Cift!=182 || Is!=48;
   UE_LOG(LogTemp,Display,TEXT("T38 BAG cift=%d is=%d"),Cift,Is);
  }
 }
 if(Kip==0)
 {
  if(Tur>=Son)
  {
   if(!bOlcum)
   {
    double SinyalSure=0;
    for(auto& K:Sokak->Kollar)SinyalSure+=K.Durus;
    UE_LOG(LogTemp,Display,TEXT("T38 AKIM kirmizi=%d durusSn=%.2f"),Sokak->KirmizidaArac,SinyalSure);
    Hatalar+=Sokak->KirmizidaArac;
    UE_LOG(LogTemp,Display,TEXT("T38 SON hata=%d"),Hatalar);
#if PLATFORM_WASM
    // Leave the timing ring accessible to the local browser test after arrival.
    static bool bReported=false;
    if(!bReported)
    {
     MAIN_THREAD_ASYNC_EM_ASM({ console.log("T38END " + $0); },Hatalar);
     bReported=true;
    }
#else
    FPlatformMisc::RequestExitWithStatus(false,Hatalar?1:0);
#endif
   }
   TestGaz=TestYon=0;return;
  }
  S=Bekle=Donuk=MaxD=Dakika=Hareketsiz=SonMetre=0;Kusur=0;Gecen=Mesafe=0;Temas=NAME_None;
  Ustunde.Reset();ZeminSapma=0;EnDusukHiz=1.e9;
  if(Tur>=8)
  {
   Hat=Izmir::FYol();
   for(auto& R0:T41::T41Rota)if(R0[2]==Tur-8)Hat.Ekle(FVector(R0[0],R0[1],0));
  }
  else Hat=Tur<7?Izmir::Deneme(Tur):Izmir::Tarif(Izmir::Durak(3),Izmir::Durak(9));
  if(Tur==7)
  {
   M->Yerlestir(Hat.Hat[0],(Hat.Konum(280)-Hat.Hat[0]).Rotation().Yaw);
   SiparisiKur(Restoranlar.Num()-3,Adresler.Num()-5,false);
   Hatalar+=FVector::Dist2D(RestoranKonum,Izmir::Durak(3))>1 ||
     FVector::Dist2D(AdresKonum,Izmir::Durak(9))>1;
   UE_LOG(LogTemp,Display,TEXT("T38 TESLIM %s -> %s sn=%.1f"),*Restoran,*Adres,KalanSure);
  }
  if(Tur==0 || Tur==3 || Tur==4)
  {
   for(auto& G:Sokak->Gecitler)G.Faz=FMath::Fmod(G.Faz+Ofset,26.);
   Sokak->IsikSaat+=Ofset;
  }
  OnceTeslim=Teslimat;
  Sokak->Akis(Hat.Hat[0].Y);
  M->Yerlestir(Hat.Hat[0],(Hat.Konum(280)-Hat.Hat[0]).Rotation().Yaw);
  Onceki=M->GetActorLocation();Kip=1;
  TestGaz=TestYon=0;
  UE_LOG(LogTemp,Display,TEXT("T38 BASLA tur=%d uzunluk=%.2f faz=%d"),Tur,Hat.Uzunluk()*.01,Ofset);
  return;
 }
 FVector Q=M->GetActorLocation();Q.Z=0;
 double V=M->IleriHiz(),L=Hat.Uzunluk();
 // Local projection prevents jumping over a hairpin onto the return lane.
 double D=1.e15,DurakS=S;
 for(int I=1;I<Hat.Hat.Num();I++)
 {
  if(Hat.Cm[I]<S-100)continue;
  if(Hat.Cm[I-1]>S+450)break;
  FVector R=FMath::ClosestPointOnSegment(Q,Hat.Hat[I-1],Hat.Hat[I]);
  double H=FVector::Dist2D(Q,R);
  if(H<D){D=H;DurakS=Hat.Cm[I-1]+FVector::Dist2D(R,Hat.Hat[I-1]);}
 }
 S=FMath::Max(S,DurakS);
 Gecen+=Dt;Mesafe+=FVector::Dist2D(Q,Onceki);MaxD=FMath::Max(MaxD,D);
 if(M->GetActorLocation().Z<-.1 || M->GetActorLocation().Z>25 || M->Sekme>0 || FVector::Dist2D(Q,Onceki)>96)Kusur++;
 Onceki=Q;
 auto Yon=[&](double U){return (Hat.Konum(U+115)-Hat.Konum(U-115)).GetSafeNormal();};
 FVector X=Yon(S);
 double Hedef=760;
 if(Izmir::Yaya(Q) || Izmir::Yaya(Hat.Konum(S+312)))Hedef=265;
 for(int J=1;J<=7;J++)
 {
  double Fark=X|Yon(S+J*95);
  if(Fark<.89)Hedef=FMath::Min(Hedef,(Fark<.4?229.:330.)+FMath::Max(0,J-3)*89.);
 }
 double Bak=FMath::Clamp(V*.46+94,225.,450.);
 FVector W=Hat.Konum(S+Bak);
#if PLATFORM_WASM
 // The oncoming coastal lane crosses toward the mosque in Konak. The
 // Wasm pilot should leave room for the van before it straightens out.
 // Only steer inside the open square. Keep the measured route unchanged.
 if(Tur==0 && W.Y < -55000.)
 {
  double Pay=FMath::SmoothStep(-60100.,-58500.,W.Y)*(1.-FMath::SmoothStep(-57400.,-55100.,W.Y));
  W.X+=115.*Pay;
 }
#endif
 FVector N=Yon(S+Bak);
 if(Tur<8 && Q.X<-1000 && !Izmir::Yaya(Q) && (X|N)>.94)W+=Izmir::Veri::Sag(N)*71;
 // t41: motorun altındaki kusurlar. Yama ve kazı izi yönlü dikdörtgen, diğerleri daire.
 for(int I=0;I<int(UE_ARRAY_COUNT(T41::Kusur));I++)
 {
  const auto& K0=T41::Kusur[I];
  const FVector Fark(Q.X-K0[0],Q.Y-K0[1],0);
  const int Tur0=K0[3];
  const double R0=Tur0>=6 && Tur0<=8?30.:Tur0<=1?FMath::Max(K0[4],K0[5])*.5:K0[4]*.5;
  if(Fark.SizeSquared()>R0*R0)continue;
  if(Tur0<=1)
  {
   const FVector Xk=-Izmir::Veri::Yon(K0[2]);
   if(FMath::Abs(Fark|Xk)>K0[4]*.5 || FMath::Abs(Fark|Izmir::Veri::Sag(Xk))>K0[5]*.5)continue;
  }
  Ustunde.Add(I);
 }
 if(FMath::Abs(M->GetActorLocation().Z-AKuryeSokak::Zemin(M->GetActorLocation()))>.01)++ZeminSapma;
 if(Gecen>4 && L-S>600)EnDusukHiz=FMath::Min(EnDusukHiz,V);
 double Aci=FRotator::NormalizeAxis((W-Q).Rotation().Yaw-M->GetActorRotation().Yaw);
 TestYon=FMath::Clamp(Aci*.055,-1.,1.);
 if(FMath::Abs(Aci)>25)Hedef=FMath::Min(225.,Hedef);
 double Dur=Sokak->DurMesafe(Q,M->GetActorForwardVector(),V,true);
 for(const auto& Y:Sokak->Yayalar)if(Y.Kavsak>=0 && Sokak->Kollar[Y.Kavsak].Yaya)
 {
  FVector R=Y.P-Q;
  double On=R|X;
  if(On>0 && On<1200 && FMath::Abs(R|Izmir::Veri::Sag(X))<308)Dur=FMath::Min(Dur,On-175.);
 }
 // Keep clear of moving traffic, including the side road at Lozan.
 for(const auto& Auto:Sokak->Servisler)
 {
  const FVector C=Auto.Kutu->GetComponentLocation(),F=Auto.Kutu->GetForwardVector();
  const FVector R=C-Q;
  const double On=R|X,Yan=R|Izmir::Veri::Sag(X),A=F|X;
  // Yield before entering a crossing. The car may still be outside the
  // near-field rectangle when the bike reaches its braking point.
  if(FMath::Abs(A)<.72 && Auto.V>25)
  {
   const double Yol=-Yan/(F|Izmir::Veri::Sag(X));
   const double Kesisim=On+Yol*A;
   if(Yol>0 && Yol<1480 && Kesisim>0 && Kesisim<1150 &&
      Yol/Auto.V<Kesisim/FMath::Max(215.,V)+1.32)
    Dur=FMath::Min(Dur,Kesisim-410.);
  }
  if(On<0 || On>1650)continue;
  const double Boy=198*FMath::Abs(A)+85*FMath::Abs(F|Izmir::Veri::Sag(X));
  const double En=85*FMath::Abs(A)+198*FMath::Abs(F|Izmir::Veri::Sag(X));
  if((FMath::Abs(Yan)<En+101 && A>-.6) ||
    (FMath::Abs(A)<.65 && FMath::Abs(Yan)<En+390 && FVector::DotProduct(R,F)<0 && Auto.V>25))
   Dur=FMath::Min(Dur,On-Boy-252.);
  if(FMath::Abs(Yan)<En+167 && On<870 && Gecen>Dakika)
   UE_LOG(LogTemp,Display,TEXT("T38 YAKIN hat=%d x=%.1f y=%.1f on=%.1f yan=%.1f aci=%.2f v=%.1f"),Auto.Hat,C.X*.01,C.Y*.01,On,Yan,A,Auto.V);
 }
 if(Dur<1500)
 {
  Hedef=FMath::Min(Hedef,FMath::Max(0.,Dur*2.32));
  if(Dur<60)Bekle+=Dt;
 }
 // A full 26-second cycle without clearing one metre is suspicious even
 // when a vehicle is still detected. Keep this separate from a normal stop.
 if(S-SonMetre>=100){SonMetre=S;Hareketsiz=0;}else Hareketsiz+=Dt;
 if(V<40 && Dur>70 && Gecen>1)Donuk+=Dt;else Donuk=0;
 TestGaz=FMath::Clamp((Hedef-V)*.029,-1.,1.);
 if(Hedef<2 && FMath::Abs(V)<37)TestGaz=0;
 if(M->SonTemas!=Temas || Gecen>Dakika)
 {
  UE_LOG(LogTemp,Display,TEXT("T38 ADIM tur=%d s=%.1f t=%.2f x=%.1f y=%.1f v=%.1f yon=%.2f d=%.2f dur=%.2f temas=%s"),Tur,S*.01,Gecen,Q.X*.01,Q.Y*.01,V,TestYon,D*.01,Dur,*M->SonTemas.ToString());
#if PLATFORM_WASM
  if(!M->SonTemas.IsNone() && M->SonTemas!=Temas)
   MAIN_THREAD_EM_ASM({console.log("T38CONTACT",UTF8ToString($0),$1,$2,$3);},TCHAR_TO_UTF8(*M->SonTemas.ToString()),Gecen,double(Q.X),double(Q.Y));
#endif
  Dakika=Gecen+1.;Temas=M->SonTemas;
 }
 const bool Bitti=L-S<135 && FVector::Dist2D(Q,Hat.Hat.Last())<300;
 if(Bitti || Donuk>3 || Hareketsiz>29 || Gecen>FMath::Max(62.,L*.005+50) || D>900 || Kaza>=0)
 {
  bool Ok=Bitti && Hareketsiz<=29 && !M->SinirDuzeltme && !Kusur && Donuk<3 && M->SonTemas.IsNone() && (Tur || (Gecen>=120 && Gecen<=240)) && (Tur!=7 || Teslimat==OnceTeslim+1);
  int Say[10]={};
  for(int I:Ustunde)++Say[T41::Kusur[I][3]];
  if(Tur>=8)Ok=Ok && !ZeminSapma && Ustunde.Num()>=5;
  UE_LOG(LogTemp,Display,TEXT("T41 SURUS tur=%d %s gecilen=%d yama=%d kazi=%d catlak=%d cukur=%d su=%d yag=%d eksik=%d cokuk=%d kirik=%d sakiz=%d zeminSapma=%d sekme=%d ortHiz=%.1f enDusukHiz=%.1f"),
   Tur,Ok?TEXT("PASS"):TEXT("FAIL"),Ustunde.Num(),Say[0],Say[1],Say[2],Say[3],Say[4],Say[5],Say[6],Say[7],Say[8],Say[9],ZeminSapma,Kusur,Gecen>0?Mesafe/Gecen:0.,EnDusukHiz>1.e8?0.:EnDusukHiz);
  if(Hareketsiz>29)UE_LOG(LogTemp,Error,TEXT("T38 TIKANMA tur=%d s=%.1f"),Tur,S*.01);
  UE_LOG(LogTemp,Display,TEXT("T38 ROTA tur=%d %s sn=%.2f m=%.2f bekle=%.2f donuk=%.2f kusur=%d maxYan=%.2f temas=%s can=%.1f teslim=%d sinir=%d"),Tur,Ok?TEXT("PASS"):TEXT("FAIL"),Gecen,Mesafe*.01,Bekle,Donuk,Kusur,MaxD*.01,*M->SonTemas.ToString(),Can,Teslimat-OnceTeslim,M->SinirDuzeltme);
#if PLATFORM_WASM
  MAIN_THREAD_ASYNC_EM_ASM({
   console.log("T38ROUTE " + JSON.stringify({route:$0, ok:$1, seconds:$2, metres:$3, wait:$4, defects:$5, contact:$6, boundary:$7}));
  },Tur,int(Ok),double(Gecen),double(Mesafe)*.01,Bekle,int(Kusur),int(!M->SonTemas.IsNone()),int(M->SinirDuzeltme));
#endif
  Hatalar+=!Ok;
  Tur++;Kip=0;TestGaz=TestYon=0;
 }
}
