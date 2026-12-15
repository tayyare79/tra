#include "RadyoEfekt.h"

namespace
{
 // RBJ biquads, transposed direct form II. State belongs to one playing source.
 struct FBant
 {
  float B0,B1,B2,A1,A2,Z1=0,Z2=0;
  enum ETur { YuksekGecir, AlcakGecir, Tepe };
  void Kur(ETur Tur,float Fs,float Hz,float Q,float Db=0)
  {
   const float W=2*PI*FMath::Min(Hz/Fs,.48f), C=FMath::Cos(W);
   const float Alpha=FMath::Sin(W)/(2*Q), A=RadyoAyar::Genlik(Db*.5f);
   const float D=1/(1+Alpha/A);
   A1=-2*C*D; A2=(1-Alpha/A)*D;
   if(Tur==Tepe)
   {
    B0=(1+Alpha*A)*D; B1=A1; B2=(1-Alpha*A)*D;
   }
   else
   {
    const float S=Tur==YuksekGecir?-1.f:1.f;
    B0=B2=(1-S*C)*.5f*D; B1=2*S*B0;
   }
   Z1=Z2=0;
  }
  FORCEINLINE float Isle(float X)
  {
   const float Y=B0*X+Z1;
   Z1=B1*X-A1*Y+Z2;
   Z2=B2*X-A2*Y;
   return Y;
  }
 };

 class FRadyoEfekt final : public FSoundEffectSource
 {
  TSharedRef<FRadyoKontrol,ESPMode::ThreadSafe> Kontrol;
  FBant Bant[6];
  int32 Kanal=0;
  float Atak=0,Birak=0,Guc=0,EsikKare=0,Surus=1,Cikis=1,Onceki=1;
 public:
  explicit FRadyoEfekt(TSharedRef<FRadyoKontrol,ESPMode::ThreadSafe> K):Kontrol(K){}
  void Init(const FSoundEffectSourceInitData& Data) override
  {
   using namespace RadyoAyar;
   Kanal=Data.NumSourceChannels;
   const float Fs=Data.SampleRate;
   for(int I=0;I<2;++I)
   {
    Bant[I].Kur(FBant::YuksekGecir,Fs,AltHz,Q);
    Bant[I+2].Kur(FBant::AlcakGecir,Fs,UstHz,Q);
   }
   Bant[4].Kur(FBant::Tepe,Fs,OrtaHz,OrtaQ,OrtaDb);
   Bant[5].Kur(FBant::Tepe,Fs,VurguHz,VurguQ,VurguDb);
   // RMS detector with the same time coefficients as acompressor.
   Atak=FMath::Min(1.f,4000.f/(Fs*AtakMs));
   Birak=FMath::Min(1.f,4000.f/(Fs*BirakMs));
   EsikKare=FMath::Square(Genlik(EsikDb));
   Surus=Genlik(TelafiDb+SurusDb);
   Cikis=Genlik(CikisDb);
   Guc=0;
   Onceki=Kontrol->Kazanc.load();
  }
  void ProcessAudio(const FSoundEffectSourceInputData& Data,float* Out) override
  {
   if(!Kanal || !Data.NumSamples)return;
   const float* In=Data.InputSourceEffectBufferPtr;
   const float Hedef=Kontrol->Kazanc.load();
   const float Adim=(Hedef-Onceki)*Kanal/Data.NumSamples;
   float Tepe=0;
   for(int32 I=0;I<Data.NumSamples;I+=Kanal)
   {
    float X=Kanal==2?.5f*(In[I]+In[I+1]):In[I];
    for(auto& B:Bant)X=B.Isle(X);
    const float Kare=X*X;
    Guc+=(Kare-Guc)*(Kare>Guc?Atak:Birak);
    if(Guc>EsikKare)X*=FMath::Pow(EsikKare/Guc,.5f*(1-1/RadyoAyar::Oran));
    // Duck after compression so the detector cannot undo speech or wind gain.
    Onceki+=Adim;
    const float Y=tanhf(X*Surus)*Cikis*Onceki;
    Tepe=FMath::Max(Tepe,FMath::Abs(Y));
    for(int32 J=0;J<Kanal;++J)Out[I+J]=Y;
   }
   Onceki=Hedef;
   if(Tepe>.001f)Kontrol->SesIslendi.store(true);
  }
 };
}
FSoundEffectBase* URadyoEfektPreset::CreateNewEffect() const
{
 return new FRadyoEfekt(Kontrol);
}
