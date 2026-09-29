import React, { useState } from "react";
import {
  Alert,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";

import { router } from "expo-router";

import AuthHeader from "../../components/auth/AuthHeader";
import AuthInput from "../../components/auth/AuthInput";
import SocialButton from "../../components/auth/SocialButton";
import { loginUser } from "@/services/auth";

import { colors, radius, spacing } from "../../theme";

export default function LoginScreen() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    if (!email.trim() || !password) {
      Alert.alert(
        "Missing information",
        "Please enter your email and password.",
      );
      return;
    }

    try {
      setLoading(true);

      const response = await loginUser({
        email: email.trim(),
        password,
      });

      console.log("Login successful:", response);

      // router.replace("/home");
      alert("Login successful");
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Unable to login. Please try again.";

      Alert.alert("Login failed", message);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleLogin = () => {
    Alert.alert(
      "Google Login",
      "Google authentication will be connected later.",
    );
  };

  const handleAppleLogin = () => {
    Alert.alert("Apple Login", "Apple authentication will be connected later.");
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <ScrollView
        contentContainerStyle={styles.content}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        <AuthHeader
          title="Welcome back"
          subtitle="Sign in to continue your journey with Lifely."
        />

        {/* Email */}
        <AuthInput
          label="Email"
          icon="✉"
          placeholder="Enter your email"
          value={email}
          onChangeText={setEmail}
          keyboardType="email-address"
        />

        {/* Password */}
        <AuthInput
          label="Password"
          icon="🔒"
          placeholder="Enter your password"
          value={password}
          onChangeText={setPassword}
          isPassword
        />

        {/* Forgot password */}
        <TouchableOpacity
          style={styles.forgotButton}
          onPress={() =>
            Alert.alert(
              "Forgot Password",
              "Password recovery will be connected later.",
            )
          }
        >
          <Text style={styles.forgotText}>Forgot password?</Text>
        </TouchableOpacity>

        {/* Sign in */}
        <TouchableOpacity
          style={styles.primaryButton}
          onPress={handleLogin}
          disabled={loading}
          activeOpacity={0.8}
        >
          <Text style={styles.primaryButtonText}>
            {loading ? "Signing in..." : "Sign In"}
          </Text>
        </TouchableOpacity>

        {/* Divider */}
        <View style={styles.dividerContainer}>
          <View style={styles.divider} />

          <Text style={styles.dividerText}>OR</Text>

          <View style={styles.divider} />
        </View>

        {/* Google */}
        <SocialButton provider="google" onPress={handleGoogleLogin} />

        {/* Apple */}
        <SocialButton provider="apple" onPress={handleAppleLogin} />

        {/* Register */}
        <View style={styles.registerContainer}>
          <Text style={styles.registerText}>Don't have an account?</Text>

          <TouchableOpacity onPress={() => router.replace("/register")}>
            <Text style={styles.registerLink}>Sign Up</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
  },

  content: {
    flexGrow: 1,

    paddingHorizontal: spacing.xl,
    paddingTop: 56,
    paddingBottom: 40,
  },

  forgotButton: {
    alignSelf: "flex-end",
    marginTop: -spacing.sm,
    marginBottom: spacing.lg,
  },

  forgotText: {
    fontSize: 13,
    fontWeight: "500",
    color: colors.primary,
  },

  primaryButton: {
    height: 54,

    alignItems: "center",
    justifyContent: "center",

    backgroundColor: colors.primary,

    borderRadius: radius.md,

    marginBottom: spacing.xl,
  },

  primaryButtonText: {
    color: colors.textWhite,

    fontSize: 16,
    fontWeight: "700",
  },

  dividerContainer: {
    flexDirection: "row",
    alignItems: "center",

    marginBottom: spacing.xl,
  },

  divider: {
    flex: 1,

    height: 1,

    backgroundColor: colors.border,
  },

  dividerText: {
    fontSize: 12,
    fontWeight: "500",

    color: colors.textSecondary,

    marginHorizontal: spacing.md,
  },

  registerContainer: {
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "center",

    marginTop: spacing.xl,
  },

  registerText: {
    fontSize: 14,
    color: colors.textSecondary,
  },

  registerLink: {
    fontSize: 14,
    fontWeight: "700",
    color: colors.primary,

    marginLeft: 5,
  },
});
