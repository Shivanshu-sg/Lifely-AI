import React from "react";
import { Dimensions, StyleSheet, Text, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { StatusBar } from "expo-status-bar";
import { Image } from "expo-image";
import { router } from "expo-router";
import { useEffect } from "react";

import { colors, spacing } from "../../theme";

const { width, height } = Dimensions.get("window");

interface SplashScreenProps {
  autoNavigate?: boolean;
}

export default function SplashScreen({
  autoNavigate = true,
}: SplashScreenProps) {
  useEffect(() => {
    const timer = setTimeout(() => {
      router.replace("/login");
    }, 2500);

    return () => clearTimeout(timer);
  }, []);

  return (
    <View style={styles.container}>
      <StatusBar style="light" />

      {/* Main background gradient */}
      <LinearGradient
        colors={["#061B31", "#082743", "#0B3458", "#0A2742"]}
        locations={[0, 0.35, 0.72, 1]}
        start={{ x: 0.15, y: 0 }}
        end={{ x: 0.9, y: 1 }}
        style={StyleSheet.absoluteFill}
      />

      {/* Glow behind logo */}
      <View style={styles.logoGlow} />

      {/* Main content */}
      <View style={styles.content}>
        {/* Lifely logo */}
        <View style={styles.logoContainer}>
          <Image
            source={require("../../../assets/images/logo.png")}
            style={styles.logoIcon}
          />
        </View>

        {/* Tagline */}
        <View style={styles.taglineContainer}>
          <Text style={styles.tagline}>Your life.</Text>

          <Text style={styles.tagline}>Our intelligence.</Text>

          <Text style={styles.tagline}>A more inclusive</Text>

          <Text style={styles.tagline}>tomorrow.</Text>
        </View>
      </View>

      {/* Bottom decorative glow */}
      <View style={styles.bottomGlowContainer}>
        <LinearGradient
          colors={[
            "transparent",
            "rgba(20, 174, 235, 0.12)",
            "rgba(20, 174, 235, 0.30)",
          ]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={styles.bottomGlow}
        />

        {/* Curved lines */}
        <View style={styles.curveOuter}>
          <View style={styles.curveInner} />
        </View>
      </View>

      {/* Bottom branding */}
      <View style={styles.bottomBrand}>
        <Text style={styles.bottomBrandText}>Lifely</Text>

        <Text style={styles.bottomBrandDot}>•</Text>

        <Text style={styles.bottomBrandText}>AI Personal Assistant</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  // --------------------------------------------------
  // Container
  // --------------------------------------------------

  container: {
    flex: 1,
    backgroundColor: colors.primaryDark,
    overflow: "hidden",
  },

  // --------------------------------------------------
  // Main content
  // --------------------------------------------------

  content: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",

    paddingHorizontal: spacing.xxl,
    paddingBottom: height * 0.08,
  },

  // --------------------------------------------------
  // Logo glow
  // --------------------------------------------------

  logoGlow: {
    position: "absolute",

    width: width * 0.85,
    height: width * 0.85,

    borderRadius: width,

    backgroundColor: "rgb(198, 228, 246)",

    alignSelf: "center",

    top: height * 0.18,

    transform: [
      {
        scale: 1.15,
      },
    ],
  },

  // --------------------------------------------------
  // Logo
  // --------------------------------------------------

  logoContainer: {
    alignItems: "center",
    justifyContent: "center",
  },

  logoIcon: {
    width: 315,
    height: 315,

    marginBottom: spacing.lg,

    position: "relative",
  },

  // Vertical part of logo
  logoVertical: {
    position: "absolute",

    left: 18,
    bottom: 22,

    width: 20,
    height: 76,

    borderRadius: 12,

    backgroundColor: colors.accentLight,

    transform: [
      {
        rotate: "-8deg",
      },
    ],
  },

  // Bottom horizontal part
  logoBase: {
    position: "absolute",

    left: 20,
    bottom: 14,

    width: 72,
    height: 18,

    borderRadius: 12,

    backgroundColor: colors.accent,

    transform: [
      {
        rotate: "-4deg",
      },
    ],
  },

  // Person's head
  logoHead: {
    position: "absolute",

    right: 18,
    top: 18,

    width: 28,
    height: 28,

    borderRadius: 20,

    backgroundColor: colors.accentLight,
  },

  // Person's body
  logoBody: {
    position: "absolute",

    right: 12,
    top: 48,

    width: 54,
    height: 38,

    borderTopLeftRadius: 28,
    borderTopRightRadius: 28,
    borderBottomLeftRadius: 18,
    borderBottomRightRadius: 18,

    backgroundColor: colors.accent,

    transform: [
      {
        rotate: "-12deg",
      },
    ],
  },

  // --------------------------------------------------
  // Lifely text
  // --------------------------------------------------

  logoText: {
    color: colors.textWhite,

    fontSize: 46,
    fontWeight: "700",

    letterSpacing: -1.5,

    marginTop: -4,
  },

  logoSubtitle: {
    color: "rgba(255,255,255,0.78)",

    fontSize: 10,
    fontWeight: "600",

    letterSpacing: 3,

    marginTop: 5,
  },

  // --------------------------------------------------
  // Tagline
  // --------------------------------------------------

  taglineContainer: {
    alignSelf: "flex-start",

    marginTop: 58,

    paddingLeft: spacing.sm,
  },

  tagline: {
    color: "rgba(255,255,255,0.94)",

    fontSize: 22,
    lineHeight: 31,

    fontWeight: "400",

    letterSpacing: 0.1,
  },

  // --------------------------------------------------
  // Bottom decoration
  // --------------------------------------------------

  bottomGlowContainer: {
    position: "absolute",

    left: 0,
    right: 0,
    bottom: 0,

    height: height * 0.27,

    overflow: "hidden",
  },

  bottomGlow: {
    position: "absolute",

    width: width * 1.4,
    height: height * 0.18,

    left: -width * 0.2,
    bottom: -height * 0.05,

    borderRadius: width,
  },

  curveOuter: {
    position: "absolute",

    width: width * 1.5,
    height: width * 0.55,

    left: -width * 0.25,
    bottom: -width * 0.38,

    borderRadius: width,

    borderTopWidth: 1,
    borderTopColor: "rgba(36, 192, 244, 0.65)",

    transform: [
      {
        rotate: "-5deg",
      },
    ],
  },

  curveInner: {
    position: "absolute",

    width: width * 1.35,
    height: width * 0.45,

    left: width * 0.05,
    top: 8,

    borderRadius: width,

    borderTopWidth: 1,
    borderTopColor: "rgba(24, 152, 211, 0.28)",
  },

  // --------------------------------------------------
  // Bottom branding
  // --------------------------------------------------

  bottomBrand: {
    position: "absolute",

    bottom: 24,

    alignSelf: "center",

    flexDirection: "row",

    alignItems: "center",
  },

  bottomBrandText: {
    color: "rgba(255,255,255,0.42)",

    fontSize: 10,

    letterSpacing: 0.7,
  },

  bottomBrandDot: {
    color: "rgba(255,255,255,0.35)",

    fontSize: 9,

    marginHorizontal: 7,
  },
});
