export type AppLocale = 'zh-CN' | 'en-US';

export type ThemeColorKey = 'green' | 'blue' | 'teal' | 'violet' | 'orange' | 'rose';

export interface AppMessages {
  homeTitle: string;
  homeSubtitle: string;
  readyTitle: string;
  readyDescription: string;
  readyBadge: string;
  themeColorLabel: string;
  themeColors: Record<ThemeColorKey, string>;
}

export const APP_MESSAGES: Record<AppLocale, AppMessages> = {
  'zh-CN': {
    homeTitle: '首页',
    homeSubtitle: '初始化完成，公共基础已接入；业务功能待扩展。',
    readyTitle: '工程骨架已就绪',
    readyDescription: '依赖、设计令牌、默认 MUI 主题预设、应用壳、请求层、测试支持、MUI X Community 与 admin-kit 复合组件已通过版本化依赖接入；请按业务需求扩展页面与接口。',
    readyBadge: '已就绪',
    themeColorLabel: '主题色',
    themeColors: {
      green: '绿色',
      blue: '蓝色',
      teal: '青色',
      violet: '紫色',
      orange: '橙色',
      rose: '玫红色',
    },
  },
  'en-US': {
    homeTitle: 'Home',
    homeSubtitle: 'Initialization complete; shared foundations are wired and business features are ready to be added.',
    readyTitle: 'Project skeleton is ready',
    readyDescription: 'Dependencies, design tokens, the default MUI theme preset, app-shell, request layer, test support, MUI X Community and admin-kit composites are consumed through versioned packages.',
    readyBadge: 'Ready',
    themeColorLabel: 'Theme color',
    themeColors: {
      green: 'Green',
      blue: 'Blue',
      teal: 'Teal',
      violet: 'Violet',
      orange: 'Orange',
      rose: 'Rose',
    },
  },
};

export function messagesFor(locale: string): AppMessages {
  return locale === 'en-US' ? APP_MESSAGES['en-US'] : APP_MESSAGES['zh-CN'];
}
