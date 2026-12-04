"""Patch TDTransformer.joint_loss with lambda-return targets (switch to V at deviation/censoring)."""
import cleverly.learners.torch.transformer as tr
LAM = 1.0
WEIGHTED = False
CLIP = 50.0
def joint_loss(self, torch, spec, horizons, survival, has_censoring):
    types_, nodes = tr.token_layout(spec.n_nodes)
    type_index = torch.as_tensor(types_); node_index = torch.as_tensor(nodes)
    times = range(1, spec.n_nodes + 1)
    c_at = torch.as_tensor([tr.censoring_position(t) for t in times])
    l_at = torch.as_tensor([tr.covariate_position(t) for t in times])
    a_at = torch.as_tensor([tr.treatment_position(t) for t in times])
    alpha, beta = float(self.alpha), float(self.beta)
    bce = torch.nn.functional.binary_cross_entropy_with_logits
    def loss(module, batch):
        observed, counterfactual, attention, followers, at_risk = batch[:5]
        treatment, censored, event, final = batch[5:9]
        heads = tr.module_heads(module, tr.TokenBatch(observed, type_index, node_index, attention))
        q_observed = heads.q[:, c_at]
        total = torch.zeros(observed.shape[0], dtype=torch.float32)
        with torch.no_grad():
            pa = torch.sigmoid(heads.treatment[:, l_at])  # (b, T)
            pc = 1.0 - torch.sigmoid(heads.censoring[:, a_at]) if has_censoring else torch.ones_like(pa)
        for r in range(spec.n_regimens):
            if WEIGHTED:
                with torch.no_grad():
                    arm = float(r == 0)  # regimens order: always(1), never(0)
                    p = (pa if arm == 1.0 else 1.0 - pa) * pc
                    cw = torch.clamp(1.0 / torch.cumprod(torch.clamp(p, 1e-3, 1.0), dim=1), max=CLIP)
                    m = followers[:, r, :].float()
                    cw = cw / ((cw * m).sum(0) / m.sum(0).clamp(min=1.0)).clamp(min=1e-6)
            else:
                cw = None
            with torch.no_grad():
                passed = tr.module_heads(module, tr.TokenBatch(counterfactual[:, r], type_index, node_index, attention))
                later = torch.sigmoid(passed.q[:, c_at, r, :])
            for h, horizon in enumerate(horizons):
                z = None
                for t in range(horizon, 0, -1):
                    if t == horizon:
                        target = event[:, t - 1] if survival else final
                    else:
                        value = later[:, t, h]
                        nxt = torch.where(followers[:, r, t], LAM * z + (1 - LAM) * value, value)
                        target = event[:, t - 1] + (1.0 - event[:, t - 1]) * nxt if survival else nxt
                    target = torch.nan_to_num(target.detach())
                    z = target
                    term = bce(q_observed[:, t - 1, r, h], target, reduction="none")
                    if cw is not None:
                        term = term * cw[:, t - 1]
                    total = total + torch.where(followers[:, r, t - 1], term, 0.0)
        if alpha:
            term = bce(heads.treatment[:, l_at], treatment, reduction="none")
            total = total + alpha * torch.where(at_risk, term, 0.0).sum(dim=1)
        if beta and has_censoring:
            term = bce(heads.censoring[:, a_at], censored, reduction="none")
            total = total + beta * torch.where(at_risk, term, 0.0).sum(dim=1)
        return total
    return loss
tr.TDTransformer.joint_loss = joint_loss
