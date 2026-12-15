#include "KuryeHUD.h"
#include "KuryeGameMode.h"
#include "KuryeMotor.h"
#include "KuryeSes.h"
#include "KuryeSokak.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

void AKuryeHUD::Yaz(const FString& Metin, float X, float Y, const FLinearColor& Renk, UFont* Font, float Olcek, bool bOrtala)
{
	const float O = Olcek * S;
	if (bOrtala)
	{
		float W = 0.f, H = 0.f;
		GetTextSize(Metin, W, H, Font, O);
		X -= W * 0.5f;
	}
	DrawText(Metin, FLinearColor(0.f, 0.f, 0.f, 0.7f), X + 2.f * S, Y + 2.f * S, Font, O);
	DrawText(Metin, Renk, X, Y, Font, O);
}

void AKuryeHUD::DrawHUD()
{
	Super::DrawHUD();
	if (!Canvas || !GEngine)
	{
		return;
	}
	const float W = Canvas->ClipX, H = Canvas->ClipY;
	S = H / 1080.f;
	UFont* Buyuk = GEngine->GetLargeFont();
	UFont* Orta = GEngine->GetMediumFont();
	const FLinearColor Panel(0.006f, 0.015f, 0.03f, 0.83f);
	const FLinearColor HudSari(1.f, 0.78f, 0.05f), HudYesil(0.25f, 1.f, 0.45f), HudKirmizi(1.f, 0.3f, 0.25f), Beyaz(0.95f, 0.95f, 0.95f);

	AKuryeGameMode* GM = GetWorld()->GetAuthGameMode<AKuryeGameMode>();
	const AKuryeMotor* Motor = Cast<AKuryeMotor>(GetOwningPawn());

	if(GM && GM->bCekim && GM->Cekim>0 && FParse::Param(FCommandLine::Get(),TEXT("MarkaCekim")))return;
	if(!GM || !Motor || (GM->Cekim>0 && FParse::Param(FCommandLine::Get(),TEXT("Anit"))) || GM->bSehirVideo || (GM->bCekim && FParse::Param(FCommandLine::Get(),TEXT("V6"))) || (GM->bCekim && GM->Cekim!=6 && (FParse::Param(FCommandLine::Get(),TEXT("V5")) || (GM->Cekim>0 && GM->Cekim<4) || FParse::Param(FCommandLine::Get(),TEXT("V2")))))return;
	if(GM->bIsiniyor)
	{
		DrawRect(Panel,0,0,W,H);
		Yaz(TEXT("KORDON  /  İZMİR"),W/2,H*.47,HudSari,Buyuk,1.45,true);
		Yaz(TEXT("Sahne hazırlanıyor"),W/2,H*.53,Beyaz,Orta,1.1,true);
		return;
	}
	const float X=34*S,Y=32*S;
 if(GM->HasarIz>0)
 {
  for(int I=0;I<42;++I)
  {
   const float N=float(I)/42;
   const FLinearColor A(.73,.047,.021,GM->HasarIz*(1-N)*(1-N));
   float V=H*.16/42,U=W*.103/42;
   DrawRect(A,0,I*V,W,V+.35);DrawRect(A,0,H-(I+1)*V,W,V+.35);
   DrawRect(A,I*U,0,U+.35,H);DrawRect(A,W-(I+1)*U,0,U+.35,H);
  }
 }
 if(GM->Kaza>.68)
 {
  DrawRect(FLinearColor(.003,.011,.02,.65),0,0,W,H);
  Yaz(TEXT("Kaza yaptın"),W*.5,H*.42,Beyaz,Buyuk,2.25,true);
  Yaz(FString::Printf(TEXT("Yeniden doğuyorsun     /     -%d TL"),GM->Ceza),W*.5,H*.52,Beyaz,Orta,1.28,true);
  return;
 }
	const auto Vurgu=GM->bPaketAlindi?HudYesil:HudSari;
	const auto Soluk=FLinearColor(.65,.76,.83);
	if(GM->bSiparisVar)
	{
		FVector Kamera;
		FRotator Yon;
		GetOwningPlayerController()->GetPlayerViewPoint(Kamera,Yon);
		const FVector P=Motor->GetActorLocation(),T=GM->HedefKonum;
		// Follow the nearest longitudinal corridor, curving into the goal.
		const int N=FMath::Clamp(FMath::CeilToInt(FVector::Dist2D(P,T)/150),1,520);
		auto Rota=[&](double U)
		{
			FVector A=FMath::Lerp(P,T,U);
			double Mesafe=FMath::Abs(T.Y-P.Y);
			double Yol=AKuryeSokak::Yol(A.Y)+(A.Y<-23500?-129:P.X>720?1020:-90);
			A.X=FMath::Lerp(A.X,Yol,FMath::SmoothStep(0.,1050.,Mesafe*FMath::Min(U,1-U)));
			A.Z=AKuryeSokak::Zemin(A)+5;
			return A;
		};
		for(int I=0;I<N;I++)
		{
			auto A=Rota(double(I)/N),B=Rota((I+.76)/N);
			const double D=FVector::DotProduct(A-Kamera,Yon.Vector());
			if(D<200 || D>6000 || FVector::Dist2D(P,A)<560)continue;
			FVector U=Project(A),V=Project(B);
			if(FMath::Abs(U.X-W*.5)<W*.057 && U.Y>H*.47)continue;
			if(U.X<0 || U.X>W || U.Y<0 || U.Y>H)continue;
			float Genislik=FMath::Clamp(4800./D,1.5,6.)*S;
			DrawLine(U.X,U.Y,V.X,V.Y,Panel,Genislik+2*S);
			DrawLine(U.X,U.Y,V.X,V.Y,Vurgu,Genislik);
		}
		const float Aci=FRotator::NormalizeAxis((T-Kamera).Rotation().Yaw-Yon.Yaw);
		const int Sn=FMath::CeilToInt(GM->KalanSure);
		const float CX=W*.5;
		DrawRect(Panel,CX-192*S,Y,384*S,83*S);
		DrawRect(Vurgu,CX-192*S,Y,5*S,83*S);
		Yaz((GM->bPaketAlindi?TEXT("TESLİM   /   ")+GM->Adres:TEXT("AL   /   ")+GM->Restoran),CX,Y+8*S,Vurgu,Buyuk,1.05,true);
		Yaz(FString::Printf(TEXT("%s    %d m      /      %d:%02d"),FMath::Abs(Aci)<30?TEXT("İleri"):Aci>0?TEXT("Sağ >"):TEXT("< Sol"),
			FMath::RoundToInt(GM->HedefeMesafeMetre()),Sn/60,Sn%60),CX,Y+47*S,Sn<10?HudKirmizi:Beyaz,Orta,1.1,true);
		if(GM->bPaketAlindi)DrawRect(HudYesil,CX-192*S,Y+80*S,3.84*S*GM->PaketSagligi,3*S);
	}
	DrawRect(Panel,X,Y,226*S,108*S);
 if(GM->Ses && GM->Ses->RadyoYazisi())
 {
  const FString Baslik=TEXT("Radyo: ")+GM->Ses->RadyoBaslik();
  float En,Boy;
  GetTextSize(Baslik,En,Boy,Orta,1.1f*S);
  const float Oran=FMath::Min(1.f,(W-2*X-36*S)/FMath::Max(En,1.f));
  DrawRect(Panel,X,Y+116*S,FMath::Max(226*S,En*Oran+36*S),42*S);
  DrawRect(FLinearColor::FromSRGBColor(FColor(255,112,72)),X,Y+116*S,4*S,42*S);
  Yaz(Baslik,X+18*S,Y+126*S,Beyaz,Orta,1.1*Oran);
 }
 const FLinearColor CanRenk=GM->Can<=25?FLinearColor::FromSRGBColor(FColor(255,112,72)):Beyaz;
 Yaz(TEXT("CAN"),X+18*S,Y+73*S,CanRenk,Orta,.88);
 DrawRect(FLinearColor(.18,.21,.23),X+64*S,Y+80*S,144*S,6*S);
 DrawRect(CanRenk,X+64*S,Y+80*S,1.44*S*GM->Can,6*S);
	const FVector Konum=Motor->GetActorLocation();
 const double D=-Konum.Y;
 const TCHAR* Bolge=!GM->bSiparisModu || D>56700?TEXT("KONAK"):D<25000?TEXT("KORDON"):D<36300?TEXT("GÜNDOĞDU"):D<44800?TEXT("CUMHURİYET"):TEXT("BULVAR");
 Yaz(FString(Bolge)+TEXT("  /  İZMİR"),X+18*S,Y+8*S,HudSari,Buyuk,.92);
 if(GM->bSiparisModu)
 {
  const float U=W-X-169*S;
  DrawRect(Panel,U,Y,169*S,277*S);
  auto Satir=[&](double KonumY){return Y+(34-KonumY*.00334)*S;};
  auto Kolon=[&](double KonumX){return U+(117+KonumX*.0064)*S;};
  // Keep the sea, road and route in a single canvas tile batch. Switching
  // between lines and tiles on every scanline stalls Metal on this map.
  const FVector T=GM->HedefKonum;
  const double Lo=FMath::Min(Konum.Y,T.Y),Hi=FMath::Max(Konum.Y,T.Y);
  for(int I=6450;I>-67000;I-=400)
  {
   const float Kenar=Kolon(AKuryeSokak::Kiyi(I));
   const float OrtaX=Kolon(AKuryeSokak::Yol(I));
   const bool Aktif=GM->bSiparisVar && I>=Lo && I-400<=Hi;
   const float Yari=(Aktif?1.75f:1.f)*S;
   DrawRect(FLinearColor(.019,.16,.23,.88),Kenar,Satir(I),U+169*S-Kenar,S*1.56);
   DrawRect(Aktif?Vurgu:Soluk,OrtaX-Yari,Satir(I),2*Yari,S*1.56);
  }
  if(GM->bSiparisVar)
  {
   for(const auto& Nokta:{Konum,T})
   {
    const float A=Kolon(AKuryeSokak::Yol(Nokta.Y)),B=Kolon(Nokta.X);
    DrawRect(Vurgu,FMath::Min(A,B),Satir(Nokta.Y)-S,FMath::Abs(A-B)+S,2*S);
   }
   DrawRect(Vurgu,Kolon(T.X)-5*S,Satir(T.Y)-5*S,10*S,10*S);
  }
  const TCHAR* N[]={TEXT("Kordon"),TEXT("Gündoğdu"),TEXT("Cumhuriyet"),TEXT("Konak")};
  const float K[]={0,-29200,-40900,-61000};
  for(int I=0;I<4;I++)
  {
   Yaz(N[I],U+11*S,Satir(K[I])-9*S,Beyaz,Orta,.95);
   DrawRect(HudSari,Kolon(0)-2*S,Satir(K[I])-2*S,4*S,4*S);
  }
  const FVector F=Motor->GetActorForwardVector();
  const float A=Kolon(Konum.X),B=Satir(Konum.Y);
  for(int I:{-1,1})DrawLine(A+(F.X*9)*S,B-F.Y*9*S,A+(-F.X*6+I*F.Y*5)*S,B+(F.Y*6+I*F.X*5)*S,Beyaz,3.6*S);
 }
	Yaz(GM->bSiparisModu?FString::Printf(TEXT("%d TL      /      %d teslimat"),GM->Para,GM->Teslimat):TEXT("Serbest sürüş"),X+18*S,Y+41*S,Soluk,Orta,1.06);
	if(GM->KuralSuresi>0)
 {
  const auto Ton=GM->SonTutar<0?HudKirmizi:HudYesil;
  float En,Boy;
  GetTextSize(GM->KuralMesaji,En,Boy,Buyuk,1.12f*S);
  DrawRect(Panel,(W-En)*.5-22*S,H*.126,En+44*S,Boy+20*S);
  DrawRect(Ton,(W-En)*.5-22*S,H*.126,5*S,Boy+20*S);
  Yaz(GM->KuralMesaji,W*.5,H*.126+10*S,Ton,Buyuk,1.12,true);
 }
 if(GM->MesajSuresi>0)Yaz(GM->Mesaj,W*.5,H*.19,GM->MesajRengi,Buyuk,1.08,true);
	DrawRect(Panel,W-X-165*S,H-Y-72*S,165*S,72*S);
	Yaz(FString::Printf(TEXT("%02d"),FMath::RoundToInt(Motor->GetSpeedKmh())),W-X-148*S,H-Y-63*S,Beyaz,Buyuk,1.65);
	Yaz(TEXT("km/sa"),W-X-74*S,H-Y-41*S,HudSari,Orta,1);
	const FString Tuslar=TEXT("W/S  Gaz / fren     A/D  Dön     Boşluk  Drift     H  Korna     T  Radyo     R  Sıfırla     M  Durak     Esc  Menü");
 float Genislik,Yukseklik;
 GetTextSize(Tuslar,Genislik,Yukseklik,Orta,1.10*S);
 DrawRect(Panel,X,H-Y-42*S,Genislik+30*S,42*S);
 Yaz(Tuslar,X+15*S,H-Y-32*S,Soluk,Orta,1.10);
}
