"""PPT 生成技能 —— Deck(内容) × Style(风格) × Brand(品牌色) 组合渲染。

内容由 agent 手写 Deck（主路径）或规则法从输入文件自动切片（兜底），全程零 API。
风格与品牌色彻底解耦，自由组合。

request 契约：
  内容来源（三选一）
    deck:       dict        直接内联的 Deck（agent 手写后传入）
    deck_file:  str         指向 .deck.yaml
    input_file: str         原始输入文件（md/txt/yaml/docx），走规则法
  组合选择
    style:      str = "business_card"    风格名（assets/ppt_themes/styles/）
    brand:      str = "initiative_qi"     品牌名（assets/ppt_themes/brands/）
    page_size:  str | None                "16:9"|"a4"|"a4_portrait"，覆盖默认
    out_name:   str | None                产物文件名
  向后兼容
    variant:    str         无内容来源时，走 legacy vendor 写死脚本
"""
from __future__ import annotations

from typing import Any

from . import runner, theme
from ..base import Skill, SkillResult, TraceLink


class PptGenerationSkill(Skill):
    name = "ppt_generation"
    description = "按所选风格与品牌色，将输入内容渲染为演示/汇报 PPT（风格×品牌×内容解耦）"

    def run(self, request: dict[str, Any]) -> SkillResult:
        deck = request.get("deck")
        deck_file = request.get("deck_file")
        input_file = request.get("input_file")

        # 无新内容来源时，回退 legacy vendor（向后兼容 --variant）
        if deck is None and not deck_file and not input_file:
            return self._run_legacy(request)

        style = request.get("style", "business_card")
        brand = request.get("brand", "initiative_qi")
        try:
            out_path, meta = runner.render(
                deck=deck,
                deck_file=deck_file,
                input_file=input_file,
                style=style,
                brand=brand,
                page_size=request.get("page_size"),
                out_name=request.get("out_name"),
                out_dir=self.out_dir / "ppt",
            )
        except (theme.ThemeError, FileNotFoundError, ValueError) as exc:
            return SkillResult(skill=self.name, ok=False, message=f"PPT 生成失败：{exc}")
        except Exception as exc:  # noqa: BLE001
            return SkillResult(skill=self.name, ok=False, message=f"PPT 渲染异常：{exc}")

        traces = [
            TraceLink(
                output_ref=out_path.name,
                note=f"style={meta['style']} brand={meta['brand']} "
                f"page={meta['page_size']} source={meta['source']}",
            )
        ]
        return SkillResult(
            skill=self.name,
            ok=True,
            outputs=[out_path],
            traces=traces,
            message=(
                f"已生成 PPT：{out_path.name}（风格={meta['style']}，品牌={meta['brand']}，"
                f"{meta['slides']} 页，尺寸={meta['page_size']}）"
            ),
            extra=meta,
        )

    def _run_legacy(self, request: dict[str, Any]) -> SkillResult:
        variant = request.get("variant", "a4_portrait")
        try:
            outputs = runner.render_vendor(variant, out_dir=self.out_dir / "ppt")
        except (ValueError, FileNotFoundError) as exc:
            return SkillResult(skill=self.name, ok=False, message=str(exc))
        except Exception as exc:  # noqa: BLE001
            return SkillResult(skill=self.name, ok=False, message=f"PPT 生成失败：{exc}")
        return SkillResult(
            skill=self.name,
            ok=True,
            outputs=outputs,
            message=f"已生成 {len(outputs)} 个产物（legacy variant={variant}）",
        )
