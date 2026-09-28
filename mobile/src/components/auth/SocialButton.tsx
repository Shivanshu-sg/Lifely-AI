import React from 'react';
import {
  StyleSheet,
  Text,
  TouchableOpacity,
} from 'react-native';

import { colors, radius, spacing } from '../../theme';

interface SocialButtonProps {
  provider: 'google' | 'apple';
  onPress: () => void;
}

export default function SocialButton({
  provider,
  onPress,
}: SocialButtonProps) {
  const isGoogle = provider === 'google';

  return (
    <TouchableOpacity
      style={styles.button}
      onPress={onPress}
      activeOpacity={0.8}
    >
      <Text style={styles.icon}>
        {isGoogle ? 'G' : '●'}
      </Text>

      <Text style={styles.text}>
        {isGoogle
          ? 'Continue with Google'
          : 'Continue with Apple'}
      </Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  button: {
    height: 52,

    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',

    borderWidth: 1,
    borderColor: colors.border,

    borderRadius: radius.md,

    backgroundColor: colors.surface,

    marginBottom: spacing.md,
  },

  icon: {
    fontSize: 18,
    fontWeight: '700',
    marginRight: spacing.md,
    color: colors.text,
  },

  text: {
    fontSize: 15,
    fontWeight: '500',
    color: colors.text,
  },
});