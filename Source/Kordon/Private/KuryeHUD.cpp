#include "KuryeHUD.h"
#include "Genis.h"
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
	const FVector Konum=Motor->GetActorLocation();
 const bool Yeni=Konum.X<-1350 || Konum.Y>6200 || GM->HedefKonum.X<-2300 || GM->HedefKonum.Y>6200;
 Izmir::FYol Tarif;
 if(GM->bSiparisVar)
 {
  Tarif=Izmir::Tarif(Konum,GM->HedefKonum);
  FVector Kamera;
		FRotator Yon;
		GetOwningPlayerController()->GetPlayerViewPoint(Kamera,Yon);
		const FVector P=Motor->GetActorLocation(),T=GM->HedefKonum;
		// Follow the nearest longitudinal corridor, curving into the goal.
		const int N=FMath::Clamp(FMath::CeilToInt((Yeni?Tarif.Uzunluk():FVector::Dist2D(P,T))/150),1,980);
		auto Rota=[&](double U)
		{
			if(Yeni)
   {
    FVector Q=Tarif.Konum(U*Tarif.Uzunluk());Q.Z=AKuryeSokak::Zemin(Q)+8;return Q;
   }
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
		const float Aci=FRotator::NormalizeAxis(((Yeni?Tarif.Konum(1350):T)-Kamera).Rotation().Yaw-Yon.Yaw);
		const int Sn=FMath::CeilToInt(GM->KalanSure);
		const float CX=W*.5;
		DrawRect(Panel,CX-192*S,Y,384*S,83*S);
		DrawRect(Vurgu,CX-192*S,Y,5*S,83*S);
		Yaz((GM->bPaketAlindi?TEXT("TESLİM   /   ")+GM->Adres:TEXT("AL   /   ")+GM->Restoran),CX,Y+8*S,Vurgu,Buyuk,1.05,true);
		Yaz(FString::Printf(TEXT("%s    %d m      /      %d:%02d"),FMath::Abs(Aci)<30?TEXT("İleri"):Aci>0?TEXT("Sağ >"):TEXT("< Sol"),
			int(FMath::RoundToInt(Yeni?Tarif.Uzunluk()*.01:GM->HedefeMesafeMetre())),Sn/60,Sn%60),CX,Y+47*S,Sn<10?HudKirmizi:Beyaz,Orta,1.1,true);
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
	const TCHAR* Bolge=GM->bSiparisModu?Izmir::Ad(Konum):TEXT("KONAK");
 Yaz(FString(Bolge)+TEXT("  /  İZMİR"),X+18*S,Y+8*S,HudSari,Buyuk,.92);
 if(GM->bSiparisModu)
 {
  const float U=W-X-214*S;
  DrawRect(Panel,U,Y,214*S,277*S);
  auto SX=[&](double Px){return U+(39-Px*.00282)*S;};
  auto SY=[&](double Py){return Y+(70-Py*.00291)*S;};
  DrawRect(FLinearColor(.018,.124,.17,.93),U+7*S,Y+7*S,28*S,263*S);
  DrawRect(FLinearColor(.07,.25,.17,.88),SX(-28800),SY(-38700),70*S,49*S);
  auto Ciz=[&](const TArray<FVector>& Hat,FLinearColor Ton,float Boy,int Adim)
  {
   for(int I=1;I<Hat.Num();I+=Adim)
   {
    auto A=Hat[I-1],B=Hat[I];
    DrawLine(SX(A.X),SY(A.Y),SX(B.X),SY(B.Y),Ton,Boy*S);
   }
  };
  Ciz(Izmir::Harita(),FLinearColor(.37,.48,.52),1.75,2);
  if(GM->bSiparisVar)
  {
   Ciz(Tarif.Hat,Vurgu,3.3,1);
   const auto T=GM->HedefKonum;
   DrawRect(Vurgu,SX(T.X)-4*S,SY(T.Y)-4*S,8*S,8*S);
  }
  Yaz(TEXT("Gar"),SX(-31400),SY(-10500),Beyaz,Orta,.88);
  Yaz(TEXT("Kültürpark"),SX(-30300),SY(-44400),Beyaz,Orta,.76);
  Yaz(TEXT("Konak"),SX(-4400),SY(-59400),Beyaz,Orta,.88);
  Yaz(TEXT("Kordon"),SX(-4000),SY(-35300),Beyaz,Orta,.85);
  Yaz(TEXT("Kıbrıs Ş."),SX(-12300),SY(-18100),Beyaz,Orta,.78);
  const FVector F=Motor->GetActorForwardVector();
  const float A=SX(Konum.X),B=SY(Konum.Y);
  for(int I:{-1,1})DrawLine(A-F.X*10*S,B-F.Y*10*S,A+(F.X*5+I*F.Y*5)*S,B+(F.Y*5-I*F.X*5)*S,Beyaz,3.5*S);
  if(Izmir::Yaya(Konum))
  {
   DrawRect(Panel,U,Y+284*S,214*S,36*S);
   Yaz(TEXT("Yaya bölgesi, 10 km/sa"),U+107*S,Y+292*S,Motor->GetSpeedKmh()>10.1?HudKirmizi:HudSari,Orta,.95,true);
  }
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
