import React, { useState } from "react";
import {
  ActivityIndicator,
  Alert,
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
import { createProfile } from "../../services/profile";

export default function RoutinePage() {
  const { data, updateData, resetData } =
    useOnboarding();

  const [routine, setRoutine] = useState(
    data.routineDescription
  );

  const [loading, setLoading] = useState(false);

  const handleFinish = async () => {
    if (!routine.trim()) {
      Alert.alert(
        "Tell us about your routine",
        "Please describe your typical daily routine."
      );

      return;
    }

    updateData({
      routineDescription: routine.trim(),
    });

    try {
      setLoading(true);

      const profile = await createProfile({
        display_name: `${data.firstName} ${data.lastName}`,
        dob: data.dob,
        disability_type: data.disabilityType,
        profession: data.profession,
        mobility_type: data.mobilityType,
        assistive_device: data.assistiveDevice,
        accessibility_notes: data.accessibilityNotes,
        routine_description: routine.trim(),
      });

      console.log("Profile created:", profile);

      resetData();

      Alert.alert(
        "You're all set!",
        "Your Lifely profile has been created.",
        [
          {
            text: "Continue",
            onPress: () => alert("You're all set!"),
          },
        ]
      );
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Unable to create your profile.";

      Alert.alert(
        "Something went wrong",
        message
      );
    } finally {
      setLoading(false);
    }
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
        showsVerticalScrollIndicator={false}
      >
        <OnboardingProgress current={7} />

        <Text style={styles.step}>STEP 7 OF 7</Text>

        <Text style={styles.title}>
          Tell us about your routine
        </Text>

        <Text style={styles.subtitle}>
          Describe a typical day. Lifely will use this
          information to personalize your experience.
        </Text>

        <TextInput
          style={styles.textArea}
          placeholder="For example: I wake up around 7 AM, study from 9 AM to 1 PM, take a rest in the afternoon..."
          placeholderTextColor="#8A969E"
          value={routine}
          onChangeText={setRoutine}
          multiline
          textAlignVertical="top"
        />

        <TouchableOpacity
          style={[
            styles.button,
            loading && styles.disabledButton,
          ]}
          onPress={handleFinish}
          disabled={loading}
          activeOpacity={0.8}
        >
          {loading ? (
            <ActivityIndicator color="#FFFFFF" />
          ) : (
            <Text style={styles.buttonText}>
              Finish Setup
            </Text>
          )}
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.back}
          onPress={() => router.back()}
          disabled={loading}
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
    minHeight: 200,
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

  disabledButton: {
    opacity: 0.7,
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