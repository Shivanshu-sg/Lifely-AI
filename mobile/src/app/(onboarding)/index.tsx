import React, { useState } from "react";
import {
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import { router } from "expo-router";

import { useOnboarding } from "../../context/OnboardingContext";
import OnboardingProgress from "../../components/onboarding/OnboardingProgress";

export default function OnboardingPage1() {
  const { data, updateData } = useOnboarding();

  const [firstName, setFirstName] =
    useState(data.firstName);

  const [lastName, setLastName] =
    useState(data.lastName);

  const [dob, setDob] = useState(data.dob);

  const handleNext = () => {
    if (
      !firstName.trim() ||
      !lastName.trim() ||
      !dob.trim()
    ) {
      alert("Please fill in all fields.");
      return;
    }

    updateData({
      firstName: firstName.trim(),
      lastName: lastName.trim(),
      dob: dob.trim(),
    });

    router.push("/disability");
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
        showsVerticalScrollIndicator={false}
      >
        <OnboardingProgress current={1} />

        <Text style={styles.step}>STEP 1 OF 7</Text>

        <Text style={styles.title}>
          Tell us about yourself
        </Text>

        <Text style={styles.subtitle}>
          This helps Lifely personalize your experience.
        </Text>

        <Text style={styles.label}>First Name</Text>

        <TextInput
          style={styles.input}
          placeholder="Enter your first name"
          placeholderTextColor="#8A969E"
          value={firstName}
          onChangeText={setFirstName}
        />

        <Text style={styles.label}>Last Name</Text>

        <TextInput
          style={styles.input}
          placeholder="Enter your last name"
          placeholderTextColor="#8A969E"
          value={lastName}
          onChangeText={setLastName}
        />

        <Text style={styles.label}>Date of Birth</Text>

        <TextInput
          style={styles.input}
          placeholder="YYYY-MM-DD"
          placeholderTextColor="#8A969E"
          value={dob}
          onChangeText={setDob}
          keyboardType="numbers-and-punctuation"
        />

        <TouchableOpacity
          style={styles.button}
          onPress={handleNext}
          activeOpacity={0.8}
        >
          <Text style={styles.buttonText}>Continue</Text>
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
    paddingHorizontal: 28,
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
    marginBottom: 32,
  },

  label: {
    fontSize: 15,
    fontWeight: "600",
    color: "#26343D",
    marginBottom: 8,
  },

  input: {
    height: 58,
    backgroundColor: "#FFFFFF",
    borderWidth: 1,
    borderColor: "#D8E0E6",
    borderRadius: 16,
    paddingHorizontal: 16,
    fontSize: 16,
    color: "#26343D",
    marginBottom: 20,
  },

  button: {
    height: 60,
    borderRadius: 17,
    backgroundColor: "#0B304B",
    alignItems: "center",
    justifyContent: "center",
    marginTop: 10,
  },

  buttonText: {
    color: "#FFFFFF",
    fontSize: 17,
    fontWeight: "700",
  },
});