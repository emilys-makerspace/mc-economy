import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.font.TextAttribute;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/** Render fixed coverage plates. A .zip destination selects four-times-scale signage plates. */
class Typeset {
    public static void main(String[] args) throws Exception {
        Font font = Font.createFont(Font.TRUETYPE_FONT, new File(args[0]));
        var rows = Files.readAllLines(Path.of(args[1]));
        Path destination = Path.of(args[2]);
        if (destination.toString().endsWith(".zip")) {
            try (var archive = new ZipOutputStream(Files.newOutputStream(destination))) {
                for (String row : rows) {
                    String[] fields = row.split("\t");
                    if (java.util.Set.of("orbit", "wayline", "keystone").contains(fields[0])) continue;
                    var entry = new ZipEntry(fields[0] + ".pgm");
                    entry.setTimeLocal(java.time.LocalDateTime.of(2000, 1, 1, 0, 0));
                    archive.putNextEntry(entry);
                    archive.write(plate(font, fields, 4));
                    archive.closeEntry();
                }
            }
        } else {
            for (String row : rows) {
                String[] fields = row.split("\t");
                Files.write(destination.resolve(fields[0] + ".pgm"), plate(font, fields, 1));
            }
        }
    }

    private static byte[] plate(Font font, String[] fields, int scale) throws Exception {
        String text = fields[1];
        float size = Float.parseFloat(fields[2]);
        float tracking = Float.parseFloat(fields[3]);
        int maxWidth = Integer.parseInt(fields[4]);
        boolean pilot = fields[0].equals("crownstone");
        int height = pilot ? 20 : 24;
        var image = new BufferedImage(maxWidth * scale, height * scale, BufferedImage.TYPE_BYTE_GRAY);
        Graphics2D g = image.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_FRACTIONALMETRICS, RenderingHints.VALUE_FRACTIONALMETRICS_ON);
        var type = font.deriveFont(size).deriveFont(Map.of(TextAttribute.TRACKING, tracking));
        double advance = type.getStringBounds(text, g.getFontRenderContext()).getWidth();
        g.scale(scale * Math.min(1.0, (maxWidth - 2) / advance), scale);
        g.setFont(type);
        g.setColor(Color.WHITE);
        g.drawString(text, 1, pilot ? 16 : 17);
        g.dispose();
        int width = scale * Math.min(maxWidth, (int)Math.ceil(advance) + 2);
        var out = new ByteArrayOutputStream();
        out.write(("P5\n" + width + " " + height * scale + "\n255\n").getBytes(StandardCharsets.US_ASCII));
        for (int y = 0; y < height * scale; y++) {
            for (int x = 0; x < width; x++) out.write(image.getRaster().getSample(x, y, 0));
        }
        return out.toByteArray();
    }
}
