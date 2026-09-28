import React from 'react';
import {
  StyleSheet,
  Text,
  View,
} from 'react-native';

import { colors, spacing } from '../../theme';

interface AuthHeaderProps {
  title: string;
  subtitle: string;
}

export default function AuthHeader({
  title,
  subtitle,
}: AuthHeaderProps) {
  return (
    <View style={styles.container}>
      <View style={styles.logoContainer}>
        <View style={styles.logoIcon}>
          <View style={styles.logoVertical} />
          <View style={styles.logoBase} />
          <View style={styles.logoHead} />
          <View style={styles.logoBody} />
        </View>

        <Text style={styles.logoText}>
          Lifely
        </Text>
      </View>

      <Text style={styles.title}>
        {title}
      </Text>

      <Text style={styles.subtitle}>
        {subtitle}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    marginBottom: spacing.xl,
  },

  logoContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: spacing.xxl,
  },

  logoIcon: {
    width: 40,
    height: 40,
    position: 'relative',
    marginRight: 8,
  },

  logoVertical: {
    position: 'absolute',
    left: 7,
    bottom: 8,
    width: 8,
    height: 27,
    borderRadius: 6,
    backgroundColor: colors.accentLight,
    transform: [{ rotate: '-8deg' }],
  },

  logoBase: {
    position: 'absolute',
    left: 8,
    bottom: 5,
    width: 25,
    height: 7,
    borderRadius: 6,
    backgroundColor: colors.accent,
    transform: [{ rotate: '-4deg' }],
  },

  logoHead: {
    position: 'absolute',
    right: 6,
    top: 6,
    width: 10,
    height: 10,
    borderRadius: 10,
    backgroundColor: colors.accentLight,
  },

  logoBody: {
    position: 'absolute',
    right: 4,
    top: 17,
    width: 18,
    height: 13,
    borderRadius: 10,
    backgroundColor: colors.accent,
    transform: [{ rotate: '-12deg' }],
  },

  logoText: {
    fontSize: 26,
    fontWeight: '700',
    color: colors.primary,
  },

  title: {
    fontSize: 28,
    fontWeight: '700',
    color: colors.text,
    marginBottom: spacing.sm,
  },

  subtitle: {
    fontSize: 15,
    lineHeight: 22,
    color: colors.textSecondary,
  },
});