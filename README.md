# Rhine Profile Stats

Rhine Profile Stats 为 GitHub 个人主页生成动态 SVG 统计卡，展示近 52 周的贡献趋势。视觉灵感来自《明日方舟》莱茵生命 PV《访问》中的档案界面。

![近 52 周的 GitHub 贡献统计](activity.svg)

## 快速使用

整个过程可以直接在 GitHub 网页上完成。统计卡仓库负责生成图片，个人主页只需要引用这张图。下面用 GitHub 用户名 `octocat` 举例，操作时换成自己的用户名即可。

### 1. Fork 到自己的账号

点击本仓库右上角的 **Fork**，将 **Owner** 选为自己的个人账号，保留仓库名 `rhine-profile-stats`，点击 **Create fork**。工作流会用仓库所有者的用户名查询贡献记录，GitHub 也会在运行时提供所需的 `GITHUB_TOKEN`。

### 2. 生成第一张卡片

打开刚 Fork 的仓库，进入 **Actions**。如果页面提示工作流尚未启用，先按提示启用。之后在左侧选择 **Refresh activity card**，点击 **Run workflow**，分支选 `main`，再点击一次 **Run workflow**。

等这次运行出现绿色对勾，回到 **Code**，打开根目录的 `activity.svg`。看一眼卡片左上角的 `GITHUB / @用户名`，这里显示自己的账号，就说明第一张卡片已经生成。刚 Fork 时看到我的数据是正常的，第一次运行会把随仓库复制过来的图片更新掉。

### 3. 放到 GitHub 个人主页

打开个人主页仓库。以 `octocat` 为例，主页仓库是 `octocat/octocat`。如果还没有这个仓库，先创建一个和用户名同名的公开仓库，并勾选 **Add README**。具体操作可参考 [GitHub 的个人主页 README 指南](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)。

在主页仓库根目录的 `README.md` 中加入下面这一行，把链接里的 `octocat` 换成自己的用户名。如果 Fork 时改过仓库名，也要把链接里的 `rhine-profile-stats` 一起换掉。

```markdown
![我的 GitHub 贡献统计](https://raw.githubusercontent.com/octocat/rhine-profile-stats/main/activity.svg)
```

提交后，打开自己的 GitHub 个人主页即可看到效果。之后工作流按北京时间每天 10:17 定时运行，把新图写回同一个文件，主页里的链接可以一直用。

## 卡片里的数字怎么看

右上角是本次统计的起止日期。为了让每个点都包含完整的七天，脚本从 UTC 昨天往前取 364 天，正好分成 52 组。折线上的每个点都是这七天的贡献总数，绿色圆点标出贡献最多的一周。如果有几周并列，就标最近的那一周。系统开启「减少动态效果」时，卡片直接显示完整曲线和斜纹。

左侧的 **Total contributions** 是这 364 天的贡献总数，**Active days** 是其中有贡献的天数。同一天有多次贡献，活跃日也只算一天。**Public repos** 则取生成卡片时账号拥有的公开仓库数。

## 本地修改样式

想换配色、调字号或者改扫描线的速度，可以先改仓库根目录的 `card.svg.tmpl`。直接编辑 `activity.svg` 也能看到变化，不过下次工作流运行时就会被重新生成。

本地预览用 Python 3 即可，生成脚本只依赖标准库。脚本从环境变量 `GITHUB_TOKEN` 读取凭据来查询 GitHub API。如果本机已经通过 GitHub CLI 登录，在克隆下来的仓库根目录运行下面的命令即可。

```bash
GITHUB_TOKEN="$(gh auth token)" python3 generate.py octocat --output preview.svg
```

把 `octocat` 换成自己的用户名，用浏览器打开生成的 `preview.svg` 就能看动画。调好后把 `card.svg.tmpl` 的修改推送到自己仓库的 `main` 分支，工作流会自动重新生成主页引用的 `activity.svg`。
