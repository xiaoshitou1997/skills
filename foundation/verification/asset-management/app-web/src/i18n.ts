export type AppLocale = 'zh-CN' | 'en-US';

export type ThemeColorKey = 'green' | 'blue' | 'teal' | 'violet' | 'orange' | 'rose';

export interface AppMessages {
  appTitle: string;
  navDomain: string;
  navAssets: string;
  themeColorLabel: string;
  themeColors: Record<ThemeColorKey, string>;
  save: string;
  cancel: string;
  backToList: string;
  backToDetail: string;
  createAsset: string;
  createAssetSubmit: string;
  saveChanges: string;
  editAsset: string;
  details: string;
  edit: string;
  actionsLabel: string;
  resetFilters: string;
  updateStatus: string;
  tryAgain: string;
  saveFailed: string;
  createAssetFailed: string;
  saveAssetFailed: string;
  staleConflict: string;
  codeRequired: string;
  codeTooLong: string;
  nameRequired: string;
  nameTooLong: string;
  categoryRequired: string;
  categoryTooLong: string;
  locationTooLong: string;
  ownerTooLong: string;
  codeLabel: string;
  codePlaceholder: string;
  nameLabel: string;
  namePlaceholder: string;
  categoryLabel: string;
  categoryPlaceholder: string;
  locationLabel: string;
  locationPlaceholder: string;
  ownerLabel: string;
  ownerPlaceholder: string;
  listTitle: string;
  listSubtitle: string;
  keywordLabel: string;
  keywordPlaceholder: string;
  statusLabel: string;
  allStatuses: string;
  statuses: Record<string, string>;
  loadingList: string;
  forbiddenTitle: string;
  forbiddenList: string;
  loadListFailed: string;
  noMatchesTitle: string;
  noAssetsTitle: string;
  noMatchesDescription: string;
  noAssetsDescription: string;
  createSubtitle: string;
  forbiddenCreate: string;
  detailTitle: string;
  detailLoading: string;
  forbiddenDetail: string;
  notFoundTitle: string;
  loadDetailFailed: string;
  notFoundDescription: string;
  basicInfo: string;
  currentStatus: string;
  version: string;
  createdAt: string;
  updatedAt: string;
  statusFlow: string;
  statusUpdateFailed: string;
  retiredInfo: string;
  targetStatus: string;
  currentStatusHelper: string;
  statusUpdatedToast: string;
  editLoading: string;
  forbiddenEdit: string;
  loadAssetFailed: string;
  assetCodeSubtitle: string;
  forbiddenRole: string;
}

export const APP_MESSAGES: Record<AppLocale, AppMessages> = {
  'zh-CN': {
    appTitle: '资产管理',
    navDomain: '资产管理',
    navAssets: '资产列表',
    themeColorLabel: '主题色',
    themeColors: { green: '绿色', blue: '蓝色', teal: '青色', violet: '紫色', orange: '橙色', rose: '玫红色' },
    save: '保存',
    cancel: '取消',
    backToList: '返回列表',
    backToDetail: '返回详情',
    createAsset: '新建资产',
    createAssetSubmit: '创建资产',
    saveChanges: '保存修改',
    editAsset: '编辑资产',
    details: '详情',
    edit: '编辑',
    actionsLabel: '操作',
    resetFilters: '重置筛选',
    updateStatus: '更新状态',
    tryAgain: '请稍后重试',
    saveFailed: '保存失败',
    createAssetFailed: '创建资产失败',
    saveAssetFailed: '保存资产失败',
    staleConflict: '资产已被其他操作修改，请刷新后再保存。',
    codeRequired: '请输入资产编号',
    codeTooLong: '资产编号不能超过 64 个字符',
    nameRequired: '请输入资产名称',
    nameTooLong: '资产名称不能超过 128 个字符',
    categoryRequired: '请输入资产分类',
    categoryTooLong: '资产分类不能超过 64 个字符',
    locationTooLong: '存放位置不能超过 128 个字符',
    ownerTooLong: '责任人不能超过 64 个字符',
    codeLabel: '资产编号',
    codePlaceholder: '例如 AST-001',
    nameLabel: '资产名称',
    namePlaceholder: '例如 ThinkPad X1',
    categoryLabel: '资产分类',
    categoryPlaceholder: '例如 Laptop',
    locationLabel: '存放位置',
    locationPlaceholder: '例如 HQ-3F',
    ownerLabel: '责任人',
    ownerPlaceholder: '例如 alice',
    listTitle: '资产管理',
    listSubtitle: '维护资产主数据、查询筛选与业务状态流转。',
    keywordLabel: '关键字',
    keywordPlaceholder: '按编号或名称查询',
    statusLabel: '状态',
    allStatuses: '全部状态',
    statuses: { IDLE: '闲置', IN_USE: '使用中', MAINTENANCE: '维护中', RETIRED: '已退役' },
    loadingList: '正在加载资产列表…',
    forbiddenTitle: '无访问权限',
    forbiddenList: '当前账号没有查看资产列表的权限。',
    loadListFailed: '加载资产列表失败',
    noMatchesTitle: '未找到匹配的资产',
    noAssetsTitle: '暂无资产',
    noMatchesDescription: '请调整关键字或状态筛选后重试。',
    noAssetsDescription: '创建第一条资产记录以开始管理。',
    createSubtitle: '创建后资产初始状态为闲置（IDLE）。',
    forbiddenCreate: '当前账号没有新建资产的权限。',
    detailTitle: '资产详情',
    detailLoading: '正在加载资产详情…',
    forbiddenDetail: '当前账号没有查看该资产详情的权限。',
    notFoundTitle: '资产不存在',
    loadDetailFailed: '加载资产详情失败',
    notFoundDescription: '该资产可能已被删除或编号无效。',
    basicInfo: '基本信息',
    currentStatus: '当前状态',
    version: '版本',
    createdAt: '创建时间',
    updatedAt: '更新时间',
    statusFlow: '状态流转',
    statusUpdateFailed: '状态更新失败',
    retiredInfo: '该资产已退役，不能再变更状态。',
    targetStatus: '目标状态',
    currentStatusHelper: '当前状态：{status}',
    statusUpdatedToast: '状态已更新为「{status}」。',
    editLoading: '正在加载资产信息…',
    forbiddenEdit: '当前账号没有编辑该资产的权限。',
    loadAssetFailed: '加载资产失败',
    assetCodeSubtitle: '资产编号：{code}',
    forbiddenRole: '当前账号缺少管理员权限（ROLE_ADMIN），无法访问资产管理功能。',
  },
  'en-US': {
    appTitle: 'Asset management',
    navDomain: 'Asset management',
    navAssets: 'Assets',
    themeColorLabel: 'Theme color',
    themeColors: { green: 'Green', blue: 'Blue', teal: 'Teal', violet: 'Violet', orange: 'Orange', rose: 'Rose' },
    save: 'Save',
    cancel: 'Cancel',
    backToList: 'Back to list',
    backToDetail: 'Back to details',
    createAsset: 'New asset',
    createAssetSubmit: 'Create asset',
    saveChanges: 'Save changes',
    editAsset: 'Edit asset',
    details: 'Details',
    edit: 'Edit',
    actionsLabel: 'Actions',
    resetFilters: 'Reset filters',
    updateStatus: 'Update status',
    tryAgain: 'Try again later',
    saveFailed: 'Save failed',
    createAssetFailed: 'Failed to create asset',
    saveAssetFailed: 'Failed to save asset',
    staleConflict: 'The asset was modified by another operation. Refresh and save again.',
    codeRequired: 'Enter asset code',
    codeTooLong: 'Asset code must be at most 64 characters',
    nameRequired: 'Enter asset name',
    nameTooLong: 'Asset name must be at most 128 characters',
    categoryRequired: 'Enter asset category',
    categoryTooLong: 'Asset category must be at most 64 characters',
    locationTooLong: 'Location must be at most 128 characters',
    ownerTooLong: 'Owner must be at most 64 characters',
    codeLabel: 'Asset code',
    codePlaceholder: 'e.g. AST-001',
    nameLabel: 'Asset name',
    namePlaceholder: 'e.g. ThinkPad X1',
    categoryLabel: 'Category',
    categoryPlaceholder: 'e.g. Laptop',
    locationLabel: 'Location',
    locationPlaceholder: 'e.g. HQ-3F',
    ownerLabel: 'Owner',
    ownerPlaceholder: 'e.g. alice',
    listTitle: 'Asset management',
    listSubtitle: 'Maintain asset master data, filters and status transitions.',
    keywordLabel: 'Keyword',
    keywordPlaceholder: 'Search by code or name',
    statusLabel: 'Status',
    allStatuses: 'All statuses',
    statuses: { IDLE: 'Idle', IN_USE: 'In use', MAINTENANCE: 'Maintenance', RETIRED: 'Retired' },
    loadingList: 'Loading assets…',
    forbiddenTitle: 'Access denied',
    forbiddenList: 'This account does not have permission to view the asset list.',
    loadListFailed: 'Failed to load assets',
    noMatchesTitle: 'No matching assets',
    noAssetsTitle: 'No assets yet',
    noMatchesDescription: 'Adjust the keyword or status filter and try again.',
    noAssetsDescription: 'Create the first asset record to get started.',
    createSubtitle: 'New assets start in IDLE status.',
    forbiddenCreate: 'This account does not have permission to create assets.',
    detailTitle: 'Asset details',
    detailLoading: 'Loading asset details…',
    forbiddenDetail: 'This account does not have permission to view this asset.',
    notFoundTitle: 'Asset not found',
    loadDetailFailed: 'Failed to load asset details',
    notFoundDescription: 'The asset may have been deleted or the ID is invalid.',
    basicInfo: 'Basic information',
    currentStatus: 'Current status',
    version: 'Version',
    createdAt: 'Created at',
    updatedAt: 'Updated at',
    statusFlow: 'Status transition',
    statusUpdateFailed: 'Failed to update status',
    retiredInfo: 'This asset is retired and its status can no longer change.',
    targetStatus: 'Target status',
    currentStatusHelper: 'Current status: {status}',
    statusUpdatedToast: 'Status updated to "{status}".',
    editLoading: 'Loading asset details…',
    forbiddenEdit: 'This account does not have permission to edit this asset.',
    loadAssetFailed: 'Failed to load asset',
    assetCodeSubtitle: 'Asset code: {code}',
    forbiddenRole: 'This account lacks ROLE_ADMIN and cannot access asset management.',
  },
};

export function messagesFor(locale: string | undefined): AppMessages {
  return locale === 'en-US' ? APP_MESSAGES['en-US'] : APP_MESSAGES['zh-CN'];
}

export function fillTemplate(template: string, values: Record<string, string>): string {
  return Object.entries(values).reduce(
    (text, [key, value]) => text.replace(`{${key}}`, value),
    template,
  );
}

export function statusLabel(locale: AppLocale, status: string): string {
  return messagesFor(locale).statuses[status] ?? status;
}
