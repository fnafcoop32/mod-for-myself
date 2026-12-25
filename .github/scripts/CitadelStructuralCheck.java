import com.example.riftlord.worldgen.CitadelArchitecture;
import java.util.Arrays;
public class CitadelStructuralCheck {
    static final int NX=189,NY=219,NZ=229;
    static byte[] g=new byte[NX*NY*NZ];
    static int idx(int x,int y,int z){return ((x+94)*NZ+z+134)*NY+y+62;}
    static CitadelArchitecture.Material material(int x,int y,int z){byte b=g[idx(x,y,z)];return b<0?null:CitadelArchitecture.Material.values()[b];}
    public static void main(String[] args){
        Arrays.fill(g,(byte)-1);
        new CitadelArchitecture((x,y,z,m)->g[idx(x,y,z)]=(byte)m.ordinal(),-94,-62,-134,94,156,94).generate();
        int[][] towers={{0,70,14},{-50,-20,11},{55,-15,12},{-51,39,10},{45,45,11},{-28,56,8},{28,55,7},{-23,-46,7},{23,-46,7}};
        for(int[] t:towers){int bad0=0,bad1=0;for(int dx=-t[2];dx<=t[2];dx++)for(int dz=-t[2];dz<=t[2];dz++)if(Math.abs(dx)+Math.abs(dz)<=t[2]+t[2]/2){var b0=material(t[0]+dx,0,t[1]+dz);var b1=material(t[0]+dx,1,t[1]+dz);if(b0==null||b0==CitadelArchitecture.Material.AIR)bad0++;if(b1!=CitadelArchitecture.Material.ROCK && b1!=CitadelArchitecture.Material.TILE)bad1++;}if(bad0!=0||bad1!=0)throw new AssertionError("tower foundation invalid: "+Arrays.toString(t)+" y0="+bad0+" y1="+bad1);}
        var mats=CitadelArchitecture.Material.values();long[] counts=new long[mats.length];for(byte b:g)if(b>=0)counts[b]++;
        if(counts[CitadelArchitecture.Material.LANTERN.ordinal()]<25)throw new AssertionError("too few lanterns: "+counts[CitadelArchitecture.Material.LANTERN.ordinal()]);
        if(counts[CitadelArchitecture.Material.CHAIN.ordinal()]<50)throw new AssertionError("too few chains");
        for(int[] room:new int[][]{{0,7,6,6},{0,7,33,6},{-43,4,19,4},{43,4,29,4}}){int wall=0,door=0;for(int dx=-room[3]-3;dx<=room[3]+3;dx++){if(material(room[0]+dx,room[1]+3,room[2])==CitadelArchitecture.Material.BRICK)wall++;if(Math.abs(dx)<=room[3] && material(room[0]+dx,room[1]+3,room[2])==CitadelArchitecture.Material.AIR)door++;}if(wall==0||door==0)throw new AssertionError("room divider missing doorway or wall at z="+room[2]);}
        for(int x=-21;x<=21;x+=3){int roof=7+39+(24-Math.abs(x))*2/3;int first=7+39+1;if(roof-first>0 && (material(x,first,-9)!=CitadelArchitecture.Material.BRICK||material(x,first,55)!=CitadelArchitecture.Material.BRICK))throw new AssertionError("Open gable at x="+x);}
        System.out.println("PASS: all 9 towers supported at y=0 and have full y=1 plinths.");
        System.out.println("PASS: 4 room dividers, door arches and sealed hall gables.");
        System.out.println("PASS: lantern lighting present; lanterns="+counts[CitadelArchitecture.Material.LANTERN.ordinal()]+", chains="+counts[CitadelArchitecture.Material.CHAIN.ordinal()]);
    }
}
