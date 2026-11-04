"""Commande en cours : informations, provenance et appariements temporels."""

from dataclasses import dataclass, field


@dataclass
class ContexteFusion:
    action: str | None = None
    forme: str | None = None
    couleur: str | None = None
    source: tuple | None = None
    destination: tuple | None = None
    point_couleur: tuple | None = None
    references: list = field(default_factory=list)
    clics: list = field(default_factory=list)
    origines: dict = field(default_factory=dict)
    dernier_evenement: float | None = None

    def reinitialiser(self):
        self.__dict__.update(ContexteFusion().__dict__)

    def affecter(self, champ, valeur, modalite):
        ancienne = getattr(self, champ)
        if ancienne is not None and ancienne != valeur:
            raise ValueError(f"Conflit pour {champ}. Dire annuler puis recommencer.")
        if ancienne is None:
            setattr(self, champ, valeur)
            self.origines[champ] = modalite
        elif champ in {"action", "forme"} and modalite == "parole":
            # Une parole autosuffisante ne devient pas multimodale par un geste redondant.
            self.origines[champ] = "parole"

    def modalites(self):
        utiles = {"action", "forme", "couleur", "destination", "point_couleur"}
        if self.action == "deplacer":
            utiles.add("source")
        return {v for k, v in self.origines.items() if k in utiles}
