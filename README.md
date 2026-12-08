# Rhine Profile Stats

一张适合 GitHub 个人主页的动态 SVG 统计卡。视觉参考《明日方舟》莱茵生命 PV 中的档案界面。贡献折线直接显示，扫描线掠过时逐周显出下方的斜纹，随后点亮最近一次周峰值。开启「减少动态效果」会直接显示完整图表。

![PenryRen 的 GitHub 贡献统计](activity.svg)

## 嵌入主页

```markdown
![我的 GitHub 贡献统计](https://raw.githubusercontent.com/PenryRen/rhine-profile-stats/main/activity.svg?v=2)
```

## 数据与更新

GitHub Actions 每天北京时间 10:17 计划刷新，也可手动运行 **Refresh activity card**。统计范围是截至 UTC 昨日的 364 天。图表从左到右按连续七天汇总，横轴日期为该周最后一天。活跃日指贡献数大于零的日期，公开仓库数取自查询时的账户数据。

生成器使用 Python 标准库和 GitHub GraphQL API。工作流查询仓库所有者的贡献日历，用内置的 `GITHUB_TOKEN` 写回 `activity.svg`。本地设置 `GITHUB_TOKEN` 后可运行 `python3 generate.py PenryRen`。布局与动画在 `card.svg.tmpl` 中。
