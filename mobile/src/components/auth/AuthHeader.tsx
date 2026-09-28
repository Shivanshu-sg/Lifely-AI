import React from "react";
import {
  StyleSheet,
  Text,
  View,
  Image,
  useWindowDimensions,
} from "react-native";

import { colors, spacing } from "../../theme";

interface AuthHeaderProps {
  title: string;
  subtitle: string;
}

export default function AuthHeader({
  title,
  subtitle,
}: AuthHeaderProps) {
  const { width } = useWindowDimensions();

  // Keep the logo responsive on different screen sizes
  const logoWidth = Math.min(width - 70, 340);

  return (
    <View style={styles.container}>
      {/* Lifely Logo */}
      <View style={styles.logoContainer}>
        <Image
          source={require("../../../assets/images/logo_horizontal.png")}
          style={[
            styles.logo,
            {
              // width: logoWidth,
              // height: logoWidth * 0.38,
              width: 400,
              height: 200,
            },
          ]}
          resizeMode="contain"
        />
      </View>

      {/* Heading */}
      <Text style={styles.title}>{title}</Text>

      {/* Subtitle */}
      <Text style={styles.subtitle}>{subtitle}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    marginBottom: spacing.xl,
  },

  logoContainer: {
    width: "100%",
    alignItems: "center",
    justifyContent: "center",

    // More space around the logo
    marginTop: spacing.lg,
    marginBottom: 1,
  },

  logo: {
    // Width and height are controlled dynamically
    // to preserve the horizontal logo aspect ratio.
  },

  title: {
    fontSize: 28,
    fontWeight: "700",
    color: colors.text,
    marginBottom: spacing.sm,
  },

  subtitle: {
    fontSize: 15,
    lineHeight: 22,
    color: colors.textSecondary,
  },
});