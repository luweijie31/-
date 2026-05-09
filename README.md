# 太上玄天 · 奇门遁甲排盘系统

基于时家拆补转盘法的奇门遁甲在线排盘工具。

## 🎯 功能列表

- **四柱八字计算**：自动计算年柱、月柱、日柱、时柱
- **节气判断**：根据日期自动判断所属节气
- **阳遁阴遁**：自动区分阳遁九局和阴遁九局
- **九宫排盘**：
  - 地盘（地支六仪）
  - 天盘（三奇六仪）
  - 九星排布
  - 八门飞布
  - 八神排列
- **格局分析**：自动识别吉利格局和需防格局
- **用神分析**：支持事业、求职、财运、健康、婚姻等11类问题
- **方位选择**：八卦罗盘选择面朝方位
- **AI深度解读**：接入DeepSeek API进行智能断卦

## 🌐 在线访问

部署后访问：`https://luweijie31.github.io/qimen-dunjia/`

> ⚠️ 请在部署完成后填写实际访问地址

## 📱 本地使用

1. 下载 `index.html`
2. 直接用浏览器打开即可使用
3. 无需服务器，纯前端应用

## 🔑 DeepSeek API 配置

### 获取 API Key

1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com/)
2. 注册/登录账号
3. 进入 API Keys 页面创建新的 API Key
4. 复制生成的 Key

### 配置方式

1. 打开排盘页面
2. 点击右上角 ⚙️ 设置按钮
3. 输入您的 DeepSeek API Key
4. 点击保存

> 💡 API Key 仅保存在您本地浏览器中，不会上传到任何服务器

### API 费用说明

- DeepSeek API 采用按 token 计费
- 一次完整的断卦解读大约消耗 1000-2000 tokens
- 费用极低，强烈推荐体验AI解读功能

## ⚙️ 技术说明

### 排盘算法

- **方法**：时家拆补转盘法
- **特点**：
  - 以时辰为单位排盘
  - 拆补法处理局数
  - 转盘法排布星门神

### 相关概念

- **阳遁**：冬至至夏至期间，顺布六仪三奇
- **阴遁**：夏至至冬至期间，逆布六仪三奇
- **八门**：休、生、伤、杜、景、死、惊、开
- **九星**：天蓬、天芮、天冲、天辅、天禽、天心、天柱、天任、天英
- **八神**：值符、螣蛇、太阴、六合、白虎、玄武、九地、九天

## 📂 文件结构

```
qimen-dunjia/
├── index.html    # 完整排盘应用（单文件，可直接打开）
├── README.md     # 本说明文档
└── .nojekyll     # GitHub Pages 配置文件
```

## 🚀 部署到 GitHub Pages

### 方案A：独立仓库（推荐）

```bash
# 1. 在 GitHub 创建新仓库 qimen-dunjia

# 2. 克隆仓库
git clone https://github.com/luweijie31/qimen-dunjia.git
cd qimen-dunjia

# 3. 将 index.html、README.md、.nojekyll 上传到仓库根目录

# 4. 推送代码
git add .
git commit -m "Initial commit"
git push origin main

# 5. 设置 GitHub Pages
#    Settings → Pages → Source → Select "main" branch, directory "/ (root)"

# 6. 等待部署完成（1-2分钟）
#    访问 https://luweijie31.github.io/qimen-dunjia/
```

### 方案B：放在现有仓库

```bash
# 1. 进入 ai-agent 仓库
cd ai-agent

# 2. 创建目录并上传文件
mkdir -p qimen
cp /path/to/index.html qimen/

# 3. 推送代码
git add qimen/
git commit -m "Add 奇门遁甲排盘"
git push origin main

# 4. 设置 GitHub Pages（同上）
#    访问 https://luweijie31.github.io/ai-agent/qimen/
```

## ⚠️ 免责声明

- 本工具仅供学习研究奇门遁甲文化使用
- 占卜结果仅供参考，不可作为重大决策的唯一依据
- 以道御术，心存敬畏，不可执迷

## 📜 License

MIT License

---

*太上玄天 · 奇门遁甲排盘系统*
*以道御术，心存敬畏*
