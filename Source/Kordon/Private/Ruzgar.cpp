#include "KuryeSokak.h"
#include "ChaosCloth/ChaosClothingSimulationSolver.h"
#include "Chaos/TriangleMesh.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

// A tensioned hem or a side-pinned flag. Chaos Cloth integrates the particles.
// Project the grid onto its inextensible warp and weft after each solver step.
struct FKuryeBez
{
	static constexpr int W=19,H=9,N=W*H;
	UProceduralMeshComponent* Mesh=nullptr;
	TUniquePtr<Chaos::FClothingSimulationSolver> Solver;
	TArray<FVector> Pos,Rest,Normals;
	TArray<FColor> Colors;
	TArray<int> Tri;
	TArray<FVector2D> UV;
	bool Bayrak=false;
	float Saat=0;

	bool Sabit(int I)const{return Bayrak?I%W==0:I<W;}
	void Kur(AActor* Sahip,FVector L,float Aci,float Boy,bool Flag)
	{
		Bayrak=Flag;Saat=L.Y*.004;
		Mesh=NewObject<UProceduralMeshComponent>(Sahip);
		Mesh->SetWorldLocationAndRotation(L,FRotator(0,Aci,0));
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetCanEverAffectNavigation(false);
		Mesh->SetAffectDynamicIndirectLighting(false);Mesh->SetAffectDistanceFieldLighting(false);
		Mesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,Flag?TEXT("/Game/V6/Bayrak.Bayrak"):TEXT("/Game/Sokak/Kumas.Kumas")));
		Mesh->RegisterComponent();
		for(int J=0;J<H;J++)for(int I=0;I<W;I++)
		{
			double U=double(I)/(W-1),V=double(J)/(H-1);
			UV.Add({U,V});
   Rest.Add({Boy*U,Flag?11*U*FMath::Sin(9*U):0.,-(Flag?142.:31.)*V});
			Colors.Add(Flag?FColor(211,9,32):J==7?FColor(230,210,159):FColor(24,54,78));
			if(I && J){int K=J*W+I;Tri.Append({K-W-1,K-W,K,K-W-1,K,K-1});}
		}
		Pos=Rest;
		Ciz(true);
	}
	void Ciz(bool Neu)
	{
		Normals.Reset();Pos.SetNum(N);
		for(int I=0;I<N;I++)
		{
			int K=(I%W==W-1)?I-1:I;
			Normals.Add(FVector::CrossProduct(Pos[K+1]-Pos[K],FVector(0,0,-1)).GetSafeNormal());
		}
		if(Neu)Mesh->CreateMeshSection(0,Pos,Tri,Normals,UV,Colors,{},false);
		else Mesh->UpdateMeshSection(0,Pos,Normals,UV,Colors,{});
	}
	void Baslat()
	{
		Solver=MakeUnique<Chaos::FClothingSimulationSolver>();
		Solver->AddParticles(N,0);
		for(int I=0;I<N;I++)
		{
			Solver->GetAnimationPositions(0)[I]=FVector3f(Rest[I]);
			Solver->GetAnimationNormals(0)[I]=FVector3f(0,1,0);
		}
		Solver->ResetStartPose(0,N);
		TArray<Chaos::TVec3<int32>> F;
		for(int I=0;I<(W-1)*(H-1)*6;I+=3)F.Emplace(Tri[I],Tri[I+1],Tri[I+2]);
		Chaos::FTriangleMesh M(MoveTemp(F));
		Solver->SetParticleMassUniform(0,.008f,.001f,M,[this](int I){return Sabit(I);});
		Solver->SetProperties(0,.12f,0,0,0);
		Solver->SetGravity(0,{0,0,-32});
		Chaos::FVec3 Lineer(0.),Donus(0.);
		Solver->SetReferenceVelocityScale(0,Chaos::FRigidTransform3::Identity,Chaos::FRigidTransform3::Identity,Lineer,Donus,EChaosSoftsSimulationSpace::ReferenceBoneSpace,FVector3f(1),FVector3f(1e6f),FVector3f(1e6f),1,1e6,1e6,0,1,EChaosClothingSimulationSolverFictitiousForcesModel::None);
		Solver->EnableParticles(0,true);
	}
	float Ilerle(float D)
	{
		if(!Solver)Baslat();
		D=FMath::Min(D,.04f);Saat+=D;
		auto X=Solver->GetParticleXsView(0);
		auto V=Solver->GetParticleVsView(0);
		for(int I=0;I<N;I++)if(!Sabit(I))
		{
			float A=Bayrak?I%W/18.f:I/W/8.f;
			float Kuvvet=(Bayrak?1050:455)*A*FMath::Sin(Saat*4.1f-I%W*.49f+I/W*.18f);
			V[I]+=(FVector3f(0,Kuvvet,0)+(FVector3f(Rest[I])-X[I])*61.f-V[I]*4.f)*D;
		}
		Solver->Update(D);
		for(int K=0;K<4;K++)for(int I=0;I<N;I++)
		{
			if(Sabit(I)){X[I]=FVector3f(Rest[I]);continue;}
			for(int J:{1,W})if(J==1?I%W!=0:I>=W)
			{
				auto B=X[I]-X[I-J];
				auto Delta=B-B.GetSafeNormal()*float((Rest[I]-Rest[I-J]).Size());
				X[I]-=Delta*(Sabit(I-J)?1.f:.5f);
				if(!Sabit(I-J))X[I-J]+=Delta*.5f;
			}
		}
		for(int I=0;I<N;I++)Pos[I]=FVector(X[I]);
		Ciz(false);
		return FMath::Abs(Pos[N-1].Y-Rest[N-1].Y);
	}
};

void AKuryeSokak::Ruzgar(float Dt,FVector P)
{
	if(!Bezler.Num())
	{
		auto Ekle=[&](FVector L,float Aci,float Boy,bool Bayrak)
		{
			auto B=MakeShared<FKuryeBez>();
			B->Kur(this,L,Aci,Boy,Bayrak);Bezler.Add(B);
		};
		
  
  Ekle({2700,-28200,2670},39,213,true);
  Bezler.Last()->Mesh->SetWorldScale3D(FVector(5.6));
  for(int I=0;I<7;I++)Ekle({1600.+179*I,-10700.+160*I,1068},34,213,true);
		for(int I=0;I<5;I++)Ekle({Yol(-1681)-511.,-907.-309.8*I,317},-90,309.8,false);
	}
	for(auto& B:Bezler)
	{
		if(FVector::DistSquared2D(P,B->Mesh->GetComponentLocation())>(B==Bezler[0]?13200.*13200:2350.*2350))continue;
		if(B->Bayrak)continue;
  float Salinim=B->Ilerle(Dt);
		if(!B->Bayrak)Dalga=FMath::Max(Dalga,Salinim);
	}
}
