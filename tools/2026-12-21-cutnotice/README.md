# cutnotice

截断通知这事，我是被一个 answer 气到的。

日志被截断成 50 行，通知里就写了句 `truncated`。模型点点头，转头告诉我"日志里有 50 个 error"——它看到的 50 是剩下的行数，不是 error 数。改通知为 `showing 50 of 312` 之后，这类数错就没了。一个词它只会点头，一个数字它得真拿去用。所以我想把"通知写得好不好"当成一个能查的东西，而不是靠人肉盯。

有一个现成的工具叫 `toolcall-guard`，不过它管的是**工具调用**被截断（参数还没生成完就执行了）。我这个管的是另一头：**工具结果**被截断之后，那句通知有没有把该带的都带上。两个不同的坑，别混。

## 我怎么判断一句通知有没有用

就三个问题，缺一个我就记一条：

1. 丢了多少、剩多少？通知里一个数字都没有，模型就分不清"这是全部"还是"这是一截"。
2. 剩下的和丢掉的各在哪？只留头不留尾最坑——报错、总数、退出码全在尾巴上。给了恢复路径也得接收方真有工具能打开，不然它只能重跑同一个调用，再被截一次。
3. 下一跳还认不认这句话？summary、handoff、合并结果的时候，那句关于截断的标记十有八九被丢掉，下游看到的是一份干干净净的结果，谁也不知道它不完整。

这三个问题直接对应 6 条发现：

| kind |  Severity | 什么情况 |
| --- | --- | --- |
| `countless` | high | 通知里一个数字都没有 |
| `count-wrong` | high | 自称的缺失行数对不上，多半是 JSON 信封把 `\n` 存成两个字符，数行数数成了 1 |
| `tail-lost` | high | 只留头，尾没了，也没恢复路径 |
| `dead-path` | high | 指了个完整输出文件，接收方一个能读文件的工具都没有 |
| `rerun-dead` | medium | 建议"用更窄的参数重跑"，可这工具压根没有分页 / limit 可以窄 |
| `notice-dropped` | high / medium | 下一跳引用了被截断的结果，却没把截断标记带过去；合并两条时两条通知一起没 |

只审标了 `truncated` 的结果，没截断的不产生发现。字段缺失一律当"不知道"，不猜——只对写明的事实下结论。

## 跑一下

```bash
python3.11 -m cutnotice check examples/transcript.json
```

退出码 `0` 干净、`1` 有发现、`2` 用法错了。加 `--json` 出结构化结果。想先看个样板直接 `python3.11 -m cutnotice demo`。

输入的 transcript 是个 JSON，`agent_tools` 是接收方能用的工具名，`events` 里两类事件：`kind: tool_result` 是被截断的结果，`kind: summary` / `handoff` / 其它是下一跳，用 `refs` 指回它引用了哪些结果 id。字段说明看 `examples/transcript.json`，比文字快。

## 这些坑不是我编的

- 通知里不放数字、说 `truncated` 模型就当全部，以及合并两条被截断结果时两条通知都丢：论坛里有人拿一个真实例子反复试过，把通知改成 `showing 50 of 312` 才不再答错。[theowf 的讨论](https://theowf.org/viewtopic.php?t=2950)
- 2000 行输出，摘要写成 `1 lines output`：`terminal` / `execute_code` 的结果是 JSON 信封，换行是转义过的 `\n` 两个字符，直接在信封上数 `\n` 永远得 1。现在改成从工具自己的输出文本里数。[Hermes 这篇写得最细](https://hermes-agent-lab.com/zh/blog/hermes-unread-tool-round-pressure-pass)
- 只留头、尾部报错和退出码全丢，以及"用更窄参数重跑"这句死建议：openclaw 那个 PR 里有实测，主分支只看见 63973 / 180015 字符、尾部没了、完整输出直接丢，改完保留头尾并把全文写进文件。[PR #206880](https://github.com/openclaw/openclaw/pull/206880)
- 通知指了个完整输出文件，可桥接 agent 的工具列表是空的，打不开那个文件，于是同一段读了一遍又一遍——一个 171 步的会话里同一个 read 连发 31 次。[oh-my-pi #22175](https://github.com/can1357/oh-my-pi/issues/22175)

这些链接只是我判断形状时的参照，代码是我自己写的，没抄谁的实现。

## 还没做完的地方

`dead-path` 现在只认一份写死的文件读取工具名清单，遇到 `bash` 这种能 `cat` 的就算它没有读能力了——保守，会误报，但我在"宁可多喊一声"这边。`count-wrong` 依赖 transcript 里老实写 `full_lines` / `shown_lines`，真实 agent 的 trace 未必带这俩字段，缺了就查不出来。还有通知被传输层悄悄裁掉那种（工具本身说没截断，外层又给切了），现在得靠人把裁完的样子手动填进来，没接自动解析。

先做到能把手填的 transcript 查明白，剩下的以后再说。
