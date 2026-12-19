// 共享默认 MUI 主题预设：令牌语义层 → MUI theme 与组件默认覆盖的唯一通道。
// 契约真源：mv-design-system references/mui-theme-preset。
import { createTheme } from '@mui/material/styles';
import tokens from '@xiaoshitou1997/design-tokens/tokens.json' with { type: 'json' };

const THEME_MODES = new Set(['light', 'dark']);
const COLOR_PREFIX = 'color.';

export const MV_THEME_COLORS = Object.freeze([
  { key: 'green', labelKey: 'theme.color.green', light: '#2e7d32', dark: '#66bb6a' },
  { key: 'blue', labelKey: 'theme.color.blue', light: '#2563eb', dark: '#60a5fa' },
  { key: 'teal', labelKey: 'theme.color.teal', light: '#0f766e', dark: '#2dd4bf' },
  { key: 'violet', labelKey: 'theme.color.violet', light: '#6d28d9', dark: '#a78bfa' },
  { key: 'orange', labelKey: 'theme.color.orange', light: '#b45309', dark: '#fbbf24' },
  { key: 'rose', labelKey: 'theme.color.rose', light: '#be123c', dark: '#fb7185' },
]);

function findThemeColor(colorKey) {
  const preset = MV_THEME_COLORS.find((item) => item.key === colorKey);
  if (!preset) throw new TypeError(`mui-theme: 未知主题色 ${colorKey}`);
  return preset;
}

export function resolveThemeColor(colorKey = 'green', mode = 'light') {
  if (!THEME_MODES.has(mode)) throw new TypeError(`mui-theme: mode 只能是 light 或 dark，收到 ${mode}`);
  return findThemeColor(colorKey)[mode];
}

function resolveColors(mode, colorOverrides) {
  const colors = {};
  for (const [key, def] of Object.entries(tokens.color)) {
    colors[key] = def[mode];
  }
  const effectiveOverrides = { 'color.focus': resolveThemeColor(undefined, mode), ...(colorOverrides || {}) };
  for (const [key, value] of Object.entries(effectiveOverrides)) {
    if (!key.startsWith(COLOR_PREFIX)) {
      throw new TypeError(`mui-theme: 只允许覆盖语义色彩键，拒绝 ${key}`);
    }
    const colorKey = key.slice(COLOR_PREFIX.length);
    if (!Object.prototype.hasOwnProperty.call(tokens.color, colorKey)) {
      throw new TypeError(`mui-theme: 未知语义色彩键 ${key}`);
    }
    if (typeof value !== 'string' || value.trim() === '') {
      throw new TypeError(`mui-theme: 覆盖值必须是非空字符串 ${key}`);
    }
    colors[colorKey] = value;
  }
  return colors;
}

function spacingValue(key) {
  return tokens.spacing[key].value;
}

function radiusValue(key) {
  return tokens.radius[key].value;
}

function typographyStyle(key) {
  const def = tokens.typography[`size.${key}`];
  return {
    fontFamily: tokens.typography.family.value,
    fontSize: def.web,
    lineHeight: def.lineHeight,
    fontWeight: def.weight,
  };
}

function createShadows(mode) {
  return Array.from({ length: 25 }, (_, index) => {
    if (index === 0) return 'none';
    if (index <= 2) return tokens.shadow.card[mode];
    if (index <= 12) return tokens.shadow.popover[mode];
    return tokens.shadow.overlay[mode];
  });
}

export function createMvTheme(mode = 'light', colorOverrides = {}) {
  if (!THEME_MODES.has(mode)) {
    throw new TypeError(`mui-theme: mode 只能是 light 或 dark，收到 ${mode}`);
  }
  const colors = resolveColors(mode, colorOverrides);
  const c = (key) => colors[key];
  const focusRing = { outline: `2px solid ${c('focus')}`, outlineOffset: '2px' };
  const paperSurface = {
    backgroundColor: c('surface'),
    backgroundImage: 'none',
    border: `1px solid ${c('border')}`,
  };

  return createTheme({
    palette: {
      mode,
      primary: { main: c('focus'), contrastText: c('surface') },
      secondary: { main: c('text.secondary'), contrastText: c('surface') },
      success: { main: c('state.success') },
      warning: { main: c('state.warning') },
      error: { main: c('state.danger') },
      info: { main: c('state.info') },
      background: { default: c('bg'), paper: c('surface') },
      text: {
        primary: c('text.primary'),
        secondary: c('text.secondary'),
        disabled: c('text.disabled'),
      },
      divider: c('border'),
      action: {
        active: c('text.secondary'),
        disabled: c('text.disabled'),
        focus: c('focus'),
        hover: c('bg'),
        selected: c('bg'),
      },
    },
    typography: {
      fontFamily: tokens.typography.family.value,
      fontSize: Number.parseFloat(tokens.typography['size.body'].web),
      h1: typographyStyle('page-title'),
      h2: typographyStyle('headline'),
      h3: typographyStyle('title'),
      h4: typographyStyle('body-lg'),
      h5: typographyStyle('body'),
      h6: typographyStyle('body'),
      subtitle1: typographyStyle('body-lg'),
      subtitle2: typographyStyle('body'),
      body1: typographyStyle('body'),
      body2: typographyStyle('small'),
      caption: typographyStyle('caption'),
      overline: typographyStyle('caption'),
      button: {
        ...typographyStyle('body'),
        fontWeight: tokens.typography['weight.medium'].value,
        textTransform: 'none',
      },
    },
    spacing: 4,
    shape: { borderRadius: Number.parseFloat(radiusValue('md')) },
    shadows: createShadows(mode),
    components: {
      MuiCssBaseline: {
        styleOverrides: {
          body: {
            backgroundColor: c('bg'),
            color: c('text.primary'),
            fontFamily: tokens.typography.family.value,
          },
          '*': { boxSizing: 'border-box' },
          '@media (prefers-reduced-motion: reduce)': {
            '*, *::before, *::after': {
              animationDuration: '0.01ms !important',
              animationIterationCount: 1,
              transitionDuration: '0.01ms !important',
              scrollBehavior: 'auto !important',
            },
          },
        },
      },
      MuiButtonBase: {
        styleOverrides: { root: { '&:focus-visible': focusRing } },
      },
      MuiButton: {
        defaultProps: { disableElevation: true },
        styleOverrides: {
          root: {
            textTransform: 'none',
            borderRadius: radiusValue('md'),
            fontWeight: tokens.typography['weight.medium'].value,
            minHeight: 36,
            padding: `${spacingValue('8')} ${spacingValue('16')}`,
            '&:focus-visible': focusRing,
          },
          sizeSmall: {
            minHeight: 30,
            padding: `${spacingValue('4')} ${spacingValue('12')}`,
            fontSize: tokens.typography['size.small'].web,
          },
        },
      },
      MuiOutlinedInput: {
        styleOverrides: {
          root: {
            borderRadius: radiusValue('sm'),
            backgroundColor: c('surface'),
            '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
              borderColor: c('focus'),
              borderWidth: 2,
            },
            '&.Mui-error .MuiOutlinedInput-notchedOutline': {
              borderColor: c('state.danger'),
            },
          },
          notchedOutline: { borderColor: c('border') },
        },
      },
      MuiInputLabel: {
        styleOverrides: {
          root: {
            color: c('text.secondary'),
            '&.Mui-focused': { color: c('focus') },
          },
        },
      },
      MuiPaper: {
        defaultProps: { elevation: 0 },
        styleOverrides: { root: paperSurface },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            ...paperSurface,
            borderRadius: radiusValue('lg'),
            boxShadow: tokens.shadow.card[mode],
          },
        },
      },
      MuiTableHead: {
        styleOverrides: { root: { backgroundColor: c('bg') } },
      },
      MuiTableCell: {
        styleOverrides: {
          root: {
            borderBottom: `1px solid ${c('border')}`,
            padding: `${spacingValue('12')} ${spacingValue('12')}`,
            fontSize: tokens.typography['size.body'].web,
          },
          head: {
            backgroundColor: c('bg'),
            color: c('text.secondary'),
            fontWeight: tokens.typography['weight.semibold'].value,
            borderBottom: `1px solid ${c('border')}`,
          },
        },
      },
      MuiTableRow: {
        styleOverrides: { root: { '&:hover': { backgroundColor: c('bg') } } },
      },
      MuiDialog: {
        styleOverrides: {
          paper: {
            ...paperSurface,
            borderRadius: radiusValue('lg'),
            boxShadow: tokens.shadow.overlay[mode],
          },
        },
      },
      MuiPopover: {
        styleOverrides: {
          paper: {
            ...paperSurface,
            borderRadius: radiusValue('md'),
            boxShadow: tokens.shadow.popover[mode],
          },
        },
      },
      MuiMenu: {
        styleOverrides: { list: { padding: spacingValue('4') } },
      },
      MuiTooltip: {
        styleOverrides: {
          tooltip: {
            backgroundColor: c('text.primary'),
            color: c('surface'),
            borderRadius: radiusValue('sm'),
            boxShadow: tokens.shadow.popover[mode],
          },
        },
      },
      MuiAlert: {
        styleOverrides: {
          root: {
            borderRadius: radiusValue('md'),
            border: `1px solid ${c('border')}`,
          },
          standardSuccess: { borderColor: c('state.success') },
          standardWarning: { borderColor: c('state.warning') },
          standardError: { borderColor: c('state.danger') },
          standardInfo: { borderColor: c('state.info') },
        },
      },
      MuiChip: {
        styleOverrides: {
          root: {
            borderRadius: radiusValue('pill'),
            fontWeight: tokens.typography['weight.medium'].value,
          },
        },
      },
      MuiAppBar: {
        defaultProps: { elevation: 0, color: 'transparent' },
        styleOverrides: {
          root: {
            backgroundColor: c('surface'),
            color: c('text.primary'),
            boxShadow: 'none',
            borderBottom: `1px solid ${c('border')}`,
          },
        },
      },
      MuiDrawer: {
        styleOverrides: {
          paper: {
            backgroundColor: c('surface'),
            borderRight: `1px solid ${c('border')}`,
          },
        },
      },
      MuiToolbar: {
        styleOverrides: {
          root: {
            minHeight: 56,
            paddingLeft: spacingValue('24'),
            paddingRight: spacingValue('24'),
          },
        },
      },
      MuiLink: {
        styleOverrides: {
          root: { color: c('focus'), '&:focus-visible': focusRing },
        },
      },
      MuiCircularProgress: {
        styleOverrides: { root: { color: c('focus') } },
      },
      MuiLinearProgress: {
        styleOverrides: {
          root: { backgroundColor: c('bg') },
          bar: { backgroundColor: c('focus') },
        },
      },
      MuiSkeleton: {
        styleOverrides: {
          root: { backgroundColor: c('bg'), borderRadius: radiusValue('sm') },
        },
      },
      MuiSnackbar: {
        defaultProps: { anchorOrigin: { vertical: 'top', horizontal: 'right' } },
      },
    },
    transitions: {
      duration: {
        shortest: Number.parseFloat(tokens.motion['duration.fast'].value),
        shorter: Number.parseFloat(tokens.motion['duration.fast'].value),
        short: Number.parseFloat(tokens.motion['duration.base'].value),
        standard: Number.parseFloat(tokens.motion['duration.base'].value),
        complex: Number.parseFloat(tokens.motion['duration.slow'].value),
        enteringScreen: Number.parseFloat(tokens.motion['duration.base'].value),
        leavingScreen: Number.parseFloat(tokens.motion['duration.fast'].value),
      },
      easing: {
        easeIn: tokens.motion['easing.exit'].value,
        easeOut: tokens.motion['easing.entrance'].value,
        easeInOut: tokens.motion['easing.standard'].value,
        sharp: tokens.motion['easing.standard'].value,
      },
    },
  });
}

export const MV_THEME_VERSION = '0.1.0';
