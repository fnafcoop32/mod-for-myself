import com.example.riftlord.worldgen.CitadelArchitecture;
import java.util.Arrays;

public final class CitadelStructuralCheck {
    private static final int NX=189, NY=219, NZ=229;
    private static final byte[] GRID=new byte[NX*NY*NZ];
    private static int index(int x,int y,int z){return ((x+94)*NZ+z+134)*NY+y+62;}
    private static CitadelArchitecture.Material at(int x,int y,int z) {
        byte value=GRID[index(x,y,z)];
        return value<0 ? null : CitadelArchitecture.Material.values()[value];
    }
    public static void main(String[] args) {
        Arrays.fill(GRID,(byte)-1);
        new CitadelArchitecture((x,y,z,m)->GRID[index(x,y,z)]=(byte)m.ordinal(),
                -94,-62,-134,94,156,94).generate();

        int[][] towers={{0,64,14},{-50,-20,11},{55,-15,12},{-51,39,10},
                {45,45,11},{-28,56,8},{28,55,7},{-23,-46,7},{23,-46,7}};
        for(int[] t:towers) {
            for(int dx=-t[2];dx<=t[2];dx++) for(int dz=-t[2];dz<=t[2];dz++) {
                if(Math.abs(dx)+Math.abs(dz)>t[2]+t[2]/2) continue;
                var ground=at(t[0]+dx,0,t[1]+dz);
                var plinth=at(t[0]+dx,1,t[1]+dz);
                if(ground==null || ground==CitadelArchitecture.Material.AIR)
                    throw new AssertionError("Unsupported tower at y=0: "+Arrays.toString(t));
                if(plinth!=CitadelArchitecture.Material.ROCK && plinth!=CitadelArchitecture.Material.TILE)
                    throw new AssertionError("Missing tower plinth at y=1: "+Arrays.toString(t));
            }
        }

        long lanterns=0, chains=0;
        for(byte b:GRID) if(b>=0) {
            var m=CitadelArchitecture.Material.values()[b];
            if(m==CitadelArchitecture.Material.LANTERN) lanterns++;
            if(m==CitadelArchitecture.Material.CHAIN) chains++;
        }
        if(lanterns<25 || chains<50)
            throw new AssertionError("Citadel lighting missing: lanterns="+lanterns+", chains="+chains);

        // Each partition must contain solid wall sections and a traversable doorway.
        int[][] dividers={{0,7,6,6},{0,7,33,6},{-43,4,19,4},{43,4,29,4}};
        for(int[] d:dividers) {
            boolean wall=false,door=false;
            for(int dx=-d[3]-3;dx<=d[3]+3;dx++) {
                var cell=at(d[0]+dx,d[1]+3,d[2]);
                if(Math.abs(dx)<=d[3] && cell==CitadelArchitecture.Material.AIR) door=true;
                if(Math.abs(dx)>d[3] && cell==CitadelArchitecture.Material.BRICK) wall=true;
            }
            if(!wall || !door) throw new AssertionError("Missing room partition/door at z="+d[2]);
        }

        // Check the main hall's front and rear gables are sealed above the wall line.
        for(int x=-18;x<=18;x+=6) {
            int roof=7+39+(24-Math.abs(x))*2/3;
            int first=7+39+2;
            if(roof-first>2) {
                if(at(x,first,-9)!=CitadelArchitecture.Material.BRICK
                        || at(x,first,55)!=CitadelArchitecture.Material.BRICK)
                    throw new AssertionError("Open gable at x="+x);
            }
        }
        System.out.println("PASS: nine tower bases supported and bridged by full plinths.");
        System.out.println("PASS: four room dividers, open doorways, sealed hall gables.");
        System.out.println("PASS: lantern lighting present (lanterns="+lanterns+", chains="+chains+").");
    }
}
