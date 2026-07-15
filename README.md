# CyberStone Flexible Workforce Product Video

面向灵活用工、人力运营、员工服务、外包管理、流程平台和 AI 业务系统的 Codex 企业产品视频制作 Skill。

它把产品视频制作组织成一套可复用流程：业务叙事、视觉资产预生产、主视觉锁定、Remotion 实现、配音与字幕、关键帧检查、自动视频质检和交付整理。

## 适用场景

- 15-180 秒横版企业产品介绍视频。
- 移动端员工服务、入职、证明、工资、考勤、假期、客服和离职流程。
- 运营工作台、审核流程、工单协同、合规闭环和数据看板。
- 使用真实系统截图、生成式视觉资产和代码动画组合制作成片。

## 主要能力

- 用“业务动作 -> 状态变化 -> 管理价值”组织叙事。
- 支持品牌优先和 CyberStone 默认两种视觉模式。
- 内置 45 秒产品片结构，以及 15-180 秒时长规划。
- 内置高清透明科锐国际 Logo，并按确认规范从首帧到片尾固定显示在右上角。
- 约束标题折行、截图遮挡、手机滚动空白和片尾突然结束等常见问题。
- 提供员工数据脱敏、音色克隆授权和第三方服务上传规则。
- 提供环境预检、接触表、视频规格检查和交付清单脚本。

## 安装

```bash
git clone https://github.com/CyberFocus008/cyberstone-flexible-workforce-product-video.git
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R cyberstone-flexible-workforce-product-video/skills/cyberstone-flexible-workforce-product-video \
  "${CODEX_HOME:-$HOME/.codex}/skills/"
```

重新启动 Codex 或开启新任务后，使用：

```text
$cyberstone-flexible-workforce-product-video
```

示例：

```text
使用 $cyberstone-flexible-workforce-product-video，根据这些系统截图制作一支 45 秒的员工服务平台介绍视频。保持品牌视觉一致，使用真实页面作为手机屏幕内容，并完成配音、字幕和最终质检。
```

## 环境要求

- Python 3.9+
- Node.js 与 `npx`
- FFmpeg 与 FFprobe
- 制作代码动画时需要 Remotion 项目

开始制作前运行：

```bash
python3 skills/cyberstone-flexible-workforce-product-video/scripts/install_brand_asset.py \
  --project /path/to/remotion-project
python3 skills/cyberstone-flexible-workforce-product-video/scripts/preflight.py \
  --project /path/to/remotion-project
```

## 目录

```text
skills/cyberstone-flexible-workforce-product-video/
  SKILL.md
  agents/openai.yaml
  assets/brand/
  assets/project-template/
  references/
  scripts/
```

Skill 本体不包含客户截图、真实员工数据、商业字体、音乐或第三方 API 凭证。内置科锐国际 Logo 仅用于经授权的品牌视频制作，其商标权利不随本仓库的 MIT 许可一并授予。

## 隐私提示

员工服务和人力资源截图可能包含姓名、证件、联系方式、银行账户和工资信息。发送到任何外部图像、语音或视频服务前，必须按照 Skill 中的 `privacy-and-rights.md` 完成脱敏和授权检查。

## License 与品牌资产

代码和文档采用 [MIT](LICENSE) 许可。科锐国际 Logo 的使用边界见 [NOTICE](NOTICE)，使用者应先获得品牌所有方授权。
