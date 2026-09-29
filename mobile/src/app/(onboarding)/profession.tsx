import React from "react";
import {
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
} from "react-native";
import { router } from "expo-router";

import { useOnboarding } from "../../context/OnboardingContext";
import OnboardingProgress from "../../components/onboarding/OnboardingProgress";
import OptionCard from "../../components/onboarding/OptionCard";

const OPTIONS = [
  "Working Professional",
  "Student",
  "Retired",
  "Unemployed",
  "Other",
];

export default function ProfessionPage() {
  const { data, updateData } = useOnboarding();

  const handleNext = () => {
    if (!data.profession) return;

    router.push("/mobility");
  };

  return (
    <ScrollView
      style={styles.screen}
      contentContainerStyle={styles.container}
    >
      <OnboardingProgress current={3} />

      <Text style={styles.step}>STEP 3 OF 7</Text>

      <Text style={styles.title}>
        What best describes you?
      </Text>

      <Text style={styles.subtitle}>
        This helps us tailor Lifely around your daily life.
      </Text>

      {OPTIONS.map((option) => (
        <OptionCard
          key={option}
          label={option}
          selected={data.profession === option}
          onPress={() =>
            updateData({
              profession: option,
            })
          }
        />
      ))}

      <TouchableOpacity
        style={styles.button}
        onPress={handleNext}
      >
        <Text style={styles.buttonText}>Continue</Text>
      </TouchableOpacity>

      <TouchableOpacity
        style={styles.back}
        onPress={() => router.back()}
      >
        <Text style={styles.backText}>Back</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: "#F8FAFB",
  },

  container: {
    padding: 28,
    paddingTop: 60,
    paddingBottom: 40,
  },

  step: {
    fontSize: 12,
    fontWeight: "700",
    color: "#71808A",
    letterSpacing: 1,
    marginBottom: 10,
  },

  title: {
    fontSize: 29,
    fontWeight: "700",
    color: "#0B304B",
    marginBottom: 10,
  },

  subtitle: {
    fontSize: 15,
    lineHeight: 22,
    color: "#71808A",
    marginBottom: 28,
  },

  button: {
    height: 60,
    borderRadius: 17,
    backgroundColor: "#0B304B",
    alignItems: "center",
    justifyContent: "center",
    marginTop: 18,
  },

  buttonText: {
    color: "#FFFFFF",
    fontSize: 17,
    fontWeight: "700",
  },

  back: {
    alignItems: "center",
    marginTop: 18,
  },

  backText: {
    color: "#0B304B",
    fontSize: 15,
    fontWeight: "600",
  },
});