# Part 3: Assessing and modernizing Microsoft 365

## The main point
Microsoft 365 Copilot can show a user anything that user already has access to. So the biggest risk to AI readiness is not the AI itself; it is files and sites that are shared too widely. I would fix permissions, ownership and labelling first, and roll out Copilot after.

## How I would assess the current state
1. **Talk to people:** IT, security, compliance, and a few teams that use Microsoft 365 heavily, to learn the real pain points.
2. **Use the built-in reports:** Microsoft 365 admin center usage reports, Secure Score, sign-in reports, and SharePoint sharing reports.
3. **Test oversharing directly:** with a small pilot group, search and ask Copilot for sensitive terms (salary, contract, customer names) and record what comes back. This is the most direct readiness test.
4. **Write up gaps** by area, each with a risk level, an owner and the effort to fix.

## Gaps I would look for

| Area | Common gaps |
| --- | --- |
| Identity | Accounts without multi-factor authentication, old guest accounts, too many admins |
| Governance | No rules for creating Teams and sites, many without an owner, nothing ever archived |
| SharePoint | Sites shared with "everyone", links that anyone can open |
| Teams | Too many teams, sensitive files in teams that are open to the whole company |
| OneDrive | Used as a team file share, files of people who left never handed over |
| Exchange Online | Auto-forwarding to outside addresses, unclear retention |
| Microsoft Search | Poor results, important systems outside Microsoft 365 not searchable |
| Compliance | Sensitivity labels defined but not used, no data loss prevention |
| AI services | Copilot licences given out without a readiness check or usage policy |

## Recommendations

**First (0 to 3 months): secure the base**
- Multi-factor authentication for everyone; remove old guests and extra admins.
- Fix the widest sharing first (sites open to everyone, anonymous links), starting with HR, finance and legal.
- A small set of sensitivity labels (public, internal, confidential) applied by default.

**Next (3 to 6 months): govern and pilot**
- Simple rules for creating Teams and sites: at least two owners, and expiry for inactive ones.
- Retention rules agreed with legal.
- Copilot pilot with a few hundred users from different roles, with training and a clear usage policy. Measure time saved, answer quality and any data exposure.

**Then (6 to 12 months): scale**
- Roll out Copilot department by department, each only after its sites pass the oversharing check.
- Connect key non-Microsoft systems to search so Copilot can use them, with their own permissions respected.

## Adoption
- A champion in each team, role-specific examples instead of generic training, and a monthly review of usage with business owners.

## How to measure success
- Fewer sites and files shared too widely.
- More content labelled.
- No teams or sites without an owner.
- Copilot active users still using it after 90 days.
- Zero data exposure incidents linked to search or Copilot.

This is the approach I would take from what I know today. I would validate each step with the organization's Microsoft 365 administrators.
