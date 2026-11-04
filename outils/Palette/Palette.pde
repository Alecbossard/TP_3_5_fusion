/* Palette du TP : affichage et pointage, sans commande monomodale.
 * Le moteur Python decide des creations/deplacements et envoie l'objet final.
 */
import java.awt.Point;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import fr.dgac.ivy.*;

TreeMap<Integer, Forme> formes = new TreeMap<Integer, Forme>();
ConcurrentLinkedQueue<String[]> commandesIvy = new ConcurrentLinkedQueue<String[]>();
Ivy bus;
String retour = "Palette prete. Commande complete : execution apres 3 s sans complement.";

void setup() {
  size(800, 600);
  surface.setTitle("Palette multimodale");
  surface.setLocation(20, 20);
  noStroke();
  try {
    bus = new Ivy("Palette", "Palette Pret", null);
    bus.bindMsg("^Palette Afficher id=([0-9]+) forme=(CERCLE|RECTANGLE|TRIANGLE|LOSANGE) couleur=(ROUGE|VERT|BLEU) x=([0-9.]+) y=([0-9.]+)$",
      new IvyMessageListener() {
        public void receive(IvyClient client, String[] args) {
          println("Reception objet : " + join(args, " "));
          commandesIvy.add(args);
        }
      });
    bus.bindMsg("^Palette Retour=(.*)$", new IvyMessageListener() {
      public void receive(IvyClient client, String[] args) {
        commandesIvy.add(new String[]{"retour", args[0]});
      }
    });
    String adresse = System.getenv("IVYBUS");
    bus.start(adresse == null ? "127.255.255.255:2010" : adresse);
    println("Palette initialisee");
  } catch (IvyException e) {
    throw new RuntimeException("Connexion Ivy impossible", e);
  }
}

void draw() {
  String[] commande;
  while ((commande = commandesIvy.poll()) != null) {
    if (commande[0].equals("retour")) {
      retour = commande[1];
    } else {
      afficherObjet(commande);
    }
  }
  background(255);
  noStroke();
  for (Integer id : formes.keySet()) {
    Forme forme = formes.get(id);
    forme.update();
    fill(255);
    textAlign(CENTER, CENTER);
    text(id.toString(), forme.origin.x, forme.origin.y);
  }
  fill(40);
  textAlign(LEFT, TOP);
  text(retour, 10, 10, width - 20, 45);
}

void afficherObjet(String[] args) {
  println("Affichage objet : " + join(args, " "));
  int id = Integer.parseInt(args[0]);
  String nom = args[1];
  Point point = new Point(round(Float.parseFloat(args[3])), round(Float.parseFloat(args[4])));
  Forme forme;
  if (nom.equals("CERCLE")) forme = new Cercle(point);
  else if (nom.equals("RECTANGLE")) forme = new Rectangle(point);
  else if (nom.equals("TRIANGLE")) forme = new Triangle(point);
  else forme = new Losange(point);
  if (args[2].equals("ROUGE")) forme.setColor(color(210, 60, 60));
  else if (args[2].equals("VERT")) forme.setColor(color(40, 160, 90));
  else forme.setColor(color(50, 110, 210));
  formes.put(id, forme);
  try {
    bus.sendMsg("Palette Resultat id=" + id + " forme=" + nom + " couleur=" + args[2] + " x=" + args[3] + " y=" + args[4]);
  } catch (IvyException e) { println(e.getMessage()); }
}

void mousePressed() {
  try {
    bus.sendMsg("Palette Point x=" + mouseX + " y=" + mouseY);
  } catch (IvyException e) { println(e.getMessage()); }
}
