#pragma once
#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "T49BakeCommandlet.generated.h"

UCLASS()
class UT49BakeCommandlet : public UCommandlet
{
    GENERATED_BODY()
public:
    UT49BakeCommandlet();
    virtual int32 Main(const FString& Params) override;
};
