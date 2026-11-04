/*
 * Classe Rectangle
 */ 
 
public class Rectangle extends Forme {
  
  int longueur;
  
  public Rectangle(Point p) {
    super(p);
    this.longueur=90;
  }
   
  public void update() {
    fill(this.c);
    rect(this.origin.x - 45, this.origin.y - 30, 90, 60);
  }  
  
  boolean isClicked(Point p) {
    int x= (int) p.getX();
    int y= (int) p.getY();
    int x0 = (int) this.origin.getX();
    int y0 = (int) this.origin.getY();
    
    // vérifier que le rectangle est cliqué
    if (abs(x-x0) <= 45 && abs(y-y0) <= 30)
      return(true);
    else  
      return(false);
  }
  
  // Calcul du périmètre du carré
  protected double perimetre() {
    return(2*(90+60));
  }
  
  protected double aire(){
    return(90*60);
  }
}
