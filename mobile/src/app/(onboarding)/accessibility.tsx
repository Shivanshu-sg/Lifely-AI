import React, { useState } from "react";
import {
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
} from "react-native";
import { router } from "expo-router";

import { useOnboarding } from "../../context/OnboardingContext";
import OnboardingProgress from "../../components/onboarding/OnboardingProgress";

export default function AccessibilityPage() {
  const { data, updateData } = useOnboarding();

  const [notes, setNotes] = useState(
    data.accessibilityNotes
  );

  const handleNext = () => {
    updateData({
      accessibilityNotes: notes.trim(),
    });

    router.push("/routine");
  };

  return (
    <KeyboardAvoidingView
      style={styles.screen}
      behavior={
        Platform.OS === "ios" ? "padding" : "height"
      }
    >
      <ScrollView
        contentContainerStyle={styles.container}
        keyboardShouldPersistTaps="handled"
      >
        <OnboardingProgress current={6} />

        <Text style={styles.step}>STEP 6 OF 7</Text>

        <Text style={styles.title}>
          What accessibility support do you need?
        </Text>

        <Text style={styles.subtitle}>
          Tell Lifely anything that would help us make
          your experience more accessible.
        </Text>

        <TextInput
          style={styles.textArea}
          placeholder="For example: I need step-free access, reminders to rest my hands, or extra time for certain activities..."
          placeholderTextColor="#8A969E"
          value={notes}
          onChangeText={setNotes}
          multiline
          textAlignVertical="top"
        />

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
    </KeyboardAvoidingView>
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

  textArea: {
    minHeight: 180,
    backgroundColor: "#FFFFFF",
    borderWidth: 1,
    borderColor: "#D8E0E6",
    borderRadius: 18,
    padding: 16,
    fontSize: 16,
    lineHeight: 24,
    color: "#26343D",
  },

  button: {
    height: 60,
    borderRadius: 17,
    backgroundColor: "#0B304B",
    alignItems: "center",
    justifyContent: "center",
    marginTop: 24,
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