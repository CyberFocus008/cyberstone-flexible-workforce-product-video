# Remotion 制作规范

## 项目结构

```text
src/
  Root.tsx
  compositions/
  scenes/
  components/
  styles/
public/
  brand/
  source-assets/
  redacted-assets/
  generated-assets/
```

每个场景使用独立组件，最终合成单独注册 composition。需要分段交付时，再注册去除调试标记的 clean composition。

运行 `scripts/install_brand_asset.py --project /path/to/remotion-project`，将内置 `assets/brand/career-international-logo.png` 安装到 `public/brand/`。最终 composition 在所有场景和转场之上挂载一次固定品牌层，具体参数读取 `brand-overlay.md`。

## 技术基线

- 默认原生 `1920x1080`、`25fps`，用帧数定义全部时长。
- 用 `useCurrentFrame()`、`interpolate()` 和 `spring()` 驱动确定性动画。
- 不使用 `Math.random()`、当前时间、网络请求结果或不可复现的布局状态。
- 用 `staticFile()` 引用公开目录资产，避免依赖机器绝对路径。
- 使用 `visual-tokens.css` 作为颜色、字体、圆角和阴影的唯一来源。
- 固定品牌层不参与场景切换、缩放或淡入淡出，避免闪烁和位置漂移。

新项目不要先按 1280x720 编写再整体放大。只有遗留工程允许统一 wrapper 缩放，并设置明确的宽高、`transform-origin: top left` 和裁切边界。

## 场景实现

- 每个场景定义入场、主动作、结果停留和退场四个阶段。
- 组件尺寸使用稳定约束，避免标签、计数器或文字出现时改变布局。
- 主标题默认 `white-space: nowrap`；无法在安全区内正常显示时，先精简文案，再调整字号。只有分镜明确要求时才使用两行标题。
- 关键 UI 使用代码重绘；真实截图作为可信锚点，不承担全部文字可读性。
- 为开场、各核心场景和片尾保留可直接渲染的关键帧时间点。

## 手机截图

- 截图必须裁入手机屏幕遮罩，圆角、刘海和边缘不能侵入有效内容。
- 先计算屏幕视口和截图比例，再决定 `cover`、局部裁切或滚动；禁止简单缩小整张长图。
- 单次滚动通常为屏幕高度的 8%-18%，持续 1.5-2.5 秒；滚动后仍保留足够内容填满屏幕。
- 关键按钮、状态或标题在滚动结束后至少停留 0.8-1.5 秒。
- 画面说明和浮层放在预留区域，不覆盖手机内的关键内容。

## 转场与总时长

- 在场景表记录每段帧数和转场重叠帧数。
- 总帧数按最终 composition 计算，不能把各场景时长直接相加后忽略交叉重叠。
- 配音较长时优先延长当前结果状态或片尾，不要平均拉伸所有场景。
- 片尾保持独立场景，包含品牌、产品名和 2-3 个价值词。

## 渲染顺序

1. 渲染每个核心场景的中间状态与完成状态。
2. 检查标题折行、文字裁切、截图遮挡、滚动空白和图层重叠。
3. 检查首帧、转场中点和片尾的右上角 Logo 是否清晰、稳定且未被遮挡。
4. 渲染低码率全片预览，检查节奏和转场。
5. 加入最终配音和字幕，再渲染正式成片。
6. 用 `contact_sheet.py` 和 `video_qa.py` 进行最终验证。

## 命名

- `S01-topic-clean.mp4`：干净分段。
- `S01-topic-preview.mp4`：分段预览。
- `project-name-master-silent.mp4`：无声母版。
- `project-name-final-vo.mp4`：最终配音版。
- `project-name-final-vo.srt`：对应字幕。
