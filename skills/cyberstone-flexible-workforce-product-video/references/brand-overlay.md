# 固定品牌叠加规范

## 必须使用的资产

- 内置资产：`assets/brand/career-international-logo.png`
- 该文件来自用户提供的科锐国际矢量 Logo，已转换为透明高清 PNG。
- 复制项目模板时，将资产放入项目的 `public/brand/career-international-logo.png`。
- 保持原始宽高比，不裁切、不拉伸、不旋转、不重绘、不改色。

除非品牌所有方明确要求移除，否则所有正式视频都必须从首帧到片尾持续显示该 Logo。调试预览、关键帧和正式成片使用同一规则。

## 1080p 默认参数

以 `1920x1080` 为基准：

- 宽度：`220px`
- 右边距：`96px`
- 上边距：`72px`
- 不透明度：`0.92`
- 层级：高于场景、字幕和转场遮罩

其他分辨率按画布比例缩放：

```text
scaleX = canvasWidth / 1920
scaleY = canvasHeight / 1080
logoWidth = 220 * scaleX
right = 96 * scaleX
top = 72 * scaleY
```

保持 Logo 原始比例；不要分别缩放宽高。竖版或非 16:9 画幅需要先制作静态样图确认，不直接套用横版参数。

## 安全区与背景

- 从右侧安全线到画面上边缘之间不得放置主标题、手机、关键 UI、字幕、数字或高对比装饰。
- 浅色背景默认直接显示透明 Logo，不增加白底。
- 背景使 Logo 对比不足时，可增加中性白底：`rgba(255,255,255,0.88)`，四周内边距 `12-16px`，圆角不超过 `12px`，不添加粗边框。
- 不使用发光、渐变、彩色描边、强阴影或持续动画突出 Logo。
- 转场期间 Logo 保持稳定，不参与缩放、位移、模糊或淡出。

## Remotion 实现

Logo 应在最终 composition 顶层叠加一次，不要在每个场景中重复挂载：

```tsx
import {Img, staticFile} from "remotion";

export const CareerBrandMark = () => (
  <Img
    src={staticFile("brand/career-international-logo.png")}
    style={{
      position: "absolute",
      width: 220,
      height: "auto",
      right: 96,
      top: 72,
      opacity: 0.92,
      zIndex: 1000,
      pointerEvents: "none",
    }}
  />
);
```

若 composition 使用非 1920x1080 画布，通过统一画布缩放或读取视频尺寸计算参数，不在各场景内写不同数值。

## 验收

逐帧和动态检查：

- 首帧、核心功能帧、转场中点和片尾都存在 Logo。
- Logo 位置、大小和透明度始终一致，无闪烁或重置。
- Logo 边缘清晰，没有白边、黑边、锯齿或低清放大。
- Logo 不被标题、手机、字幕、遮罩或转场覆盖。
- 深浅背景切换后仍清晰，但没有抢占产品主视觉。
