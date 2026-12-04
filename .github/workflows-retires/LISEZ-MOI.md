# Workflows retirés le 4 décembre 2026

Ces neuf workflows pilotaient l'hébergement OVH depuis GitHub Actions. Ils sont rangés ici,
hors de `.github/workflows/`, donc GitHub ne les propose plus et ne les lance plus.

Raison : audit de sécurité du 4 décembre 2026. Les clés OVH ont été retirées des secrets du
dépôt et supprimées chez OVH. Sans elles, ces workflows ne peuvent plus fonctionner. Aucun
n'avait tourné depuis le 4 septembre 2026.

OVH se pilote désormais depuis le Mac de Tristan, qui a son propre accès. Les scripts
(`scripts/ovh-*.mjs`, `scripts/lib/ovh.mjs`) restent en place : ils peuvent servir depuis le Mac.

Ne pas remettre un de ces fichiers dans `.github/workflows/` ni recréer de secret OVH dans ce
dépôt sans l'accord explicite de Tristan.
