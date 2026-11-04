import java.io.*;
import java.util.*;

// Teste le vrai recognizer compile par Processing, sans ouvrir de fenetre.
public class TestGestes {
  static OneDollarIvy sketch;
  static class SketchTest extends OneDollarIvy {
    String dossier;
    SketchTest(String dossier) { this.dossier = dossier; }
    public String dataPath(String path) { return new File(dossier, path).getAbsolutePath(); }
  }

  static OneDollarIvy.Point[] points(float[][] coords) {
    OneDollarIvy.Point[] resultat = new OneDollarIvy.Point[coords.length];
    for (int i = 0; i < coords.length; i++) resultat[i] = sketch.new Point(coords[i][0], coords[i][1]);
    return resultat;
  }

  public static void main(String[] args) throws Exception {
    sketch = new SketchTest(args[1]);
    new File(args[1], "templates").mkdirs();
    OneDollarIvy.Recognizer recognizer = sketch.new Recognizer();
    for (String nom : new String[]{"rectangle", "cercle", "triangle", "losange", "deplacer"}) {
      try (DataInputStream stream = new DataInputStream(new FileInputStream(args[0] + "/" + nom + ".dat"))) {
        OneDollarIvy.Point[] trace = new OneDollarIvy.Point[64];
        for (int i = 0; i < 64; i++) trace[i] = sketch.new Point(stream.readFloat(), stream.readFloat());
        recognizer.AddTemplate(nom, trace);
      }
    }
    Map<String, float[][]> traces = new LinkedHashMap<>();
    traces.put("rectangle", new float[][]{{30,25},{240,25},{240,140},{30,140},{30,25}});
    traces.put("triangle", new float[][]{{150,20},{260,200},{40,200},{150,20}});
    traces.put("losange", new float[][]{{180,20},{280,120},{180,220},{80,120},{180,20}});
    traces.put("deplacer", new float[][]{{20,100},{260,100},{210,50},{260,100},{210,150}});
    float[][] cercle = new float[129][2];
    for (int i = 0; i < cercle.length; i++) {
      cercle[i][0] = 150 + 80 * (float)Math.cos(i * 2 * Math.PI / 128);
      cercle[i][1] = 120 + 80 * (float)Math.sin(i * 2 * Math.PI / 128);
    }
    traces.put("cercle", cercle);
    for (String nom : traces.keySet()) {
      OneDollarIvy.Result result = recognizer.Recognize(points(traces.get(nom)));
      System.out.println(nom + " -> " + result.Name + " score=" + result.Score);
      if (!nom.equals(result.Name)) throw new AssertionError("Geste mal classe : " + nom);
    }
    OneDollarIvy.Result result = recognizer.Recognize(points(new float[][]{{10,10},{10,10}}));
    if (!result.Name.equals("NONE")) throw new AssertionError("Clic immobile reconnu comme geste");
    System.out.println("5 gestes independants et trace immobile : OK");
    recognizer.AddTemplate("rectangle", points(new float[][]{{20,30},{250,30},{250,170},{20,170},{20,30}}));
    recognizer.Export();
    recognizer.Import();
    if (recognizer.Templates.length != 6) throw new AssertionError("Variantes perdues apres export/import");
    int rectangles = 0;
    for (OneDollarIvy.Template template : recognizer.Templates) if (template.Name.equals("rectangle")) rectangles++;
    if (rectangles != 2) throw new AssertionError("Apprentissage non conserve");
    System.out.println("Apprentissage, export/import et conservation de deux variantes : OK");
  }
}
