import React, {
  createContext,
  useContext,
  useState,
  ReactNode,
} from "react";

export interface OnboardingData {
  firstName: string;
  lastName: string;
  dob: string;

  disabilityType: string;
  profession: string;
  mobilityType: string;
  assistiveDevice: string;

  accessibilityNotes: string;
  routineDescription: string;
}

const initialData: OnboardingData = {
  firstName: "",
  lastName: "",
  dob: "",

  disabilityType: "",
  profession: "",
  mobilityType: "",
  assistiveDevice: "",

  accessibilityNotes: "",
  routineDescription: "",
};

interface OnboardingContextType {
  data: OnboardingData;

  updateData: (
    values: Partial<OnboardingData>
  ) => void;

  resetData: () => void;
}

const OnboardingContext =
  createContext<OnboardingContextType | undefined>(
    undefined
  );

export function OnboardingProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [data, setData] =
    useState<OnboardingData>(initialData);

  const updateData = (
    values: Partial<OnboardingData>
  ) => {
    setData((current) => ({
      ...current,
      ...values,
    }));
  };

  const resetData = () => {
    setData(initialData);
  };

  return (
    <OnboardingContext.Provider
      value={{
        data,
        updateData,
        resetData,
      }}
    >
      {children}
    </OnboardingContext.Provider>
  );
}

export function useOnboarding() {
  const context = useContext(OnboardingContext);

  if (!context) {
    throw new Error(
      "useOnboarding must be used inside OnboardingProvider"
    );
  }

  return context;
}