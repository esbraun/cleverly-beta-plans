from pathlib import Path
file=Path("tmle/src/cleverly/inference/_hidden.py")
text=file.read_text().replace('noise_options: dict[str, _Noise] = {}','noise: _Noise | None = None').replace('noise_options["noise"] = _cluster_noise','noise = _cluster_noise')
old='                    reach = max(reach, _ratio_reach(*args, B, O, alpha, **noise_options))'
assert text.count(old)==1
file.write_text(text.replace(old,'''                    candidate = (
                        _ratio_reach(*args, B, O, alpha)
                        if noise is None
                        else _ratio_reach(*args, B, O, alpha, noise=noise)
                    )
                    reach = max(reach, candidate)'''))
