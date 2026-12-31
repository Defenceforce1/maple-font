// Register only in this process. Check linked styles by family and traits.
#import <Foundation/Foundation.h>
#import <CoreText/CoreText.h>

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        if (argc != 5) return 2;
        for (int i = 1; i < argc; ++i) {
            NSURL *url = [NSURL fileURLWithPath:@(argv[i])];
            CFErrorRef error = NULL;
            if (!CTFontManagerRegisterFontsForURL((__bridge CFURLRef)url,
                                                   kCTFontManagerScopeProcess, &error)) {
                NSLog(@"Registration failed for %@: %@", url, CFBridgingRelease(error));
                return 1;
            }
        }
        NSString *family = @"Maple Mono Compact V8 L300 C300";
        CTFontRef base = CTFontCreateWithName((__bridge CFStringRef)family, 14, NULL);
        NSArray *styles = @[@"Regular", @"Italic", @"Bold", @"BoldItalic"];
        CTFontSymbolicTraits mask = kCTFontItalicTrait | kCTFontBoldTrait;
        for (unsigned i = 0; i < 4; ++i) {
            CTFontSymbolicTraits traits = (i & 1 ? kCTFontItalicTrait : 0)
                                        | (i & 2 ? kCTFontBoldTrait : 0);
            CTFontRef face = i ? CTFontCreateCopyWithSymbolicTraits(base, 14, NULL, traits, mask)
                               : (CTFontRef)CFRetain(base);
            if (!face) return 1;
            NSString *ps = CFBridgingRelease(CTFontCopyPostScriptName(face));
            NSString *expected = [@"MapleMonoCompactV8L300C300-" stringByAppendingString:styles[i]];
            UniChar chars[] = { 'A', 0x4e2d, 0x03bb, 0x3042 };
            CGGlyph glyphs[4];
            CGSize widths[4];
            if (!CTFontGetGlyphsForCharacters(face, chars, glyphs, 4)) return 1;
            CTFontGetAdvancesForGlyphs(face, kCTFontOrientationHorizontal, glyphs, widths, 4);
            NSLog(@"Expected %@, resolved %@, Latin %.3f, Han %.3f", expected, ps, widths[0].width, widths[1].width);
            if (![ps isEqual:expected] || (CTFontGetSymbolicTraits(face) & mask) != traits ||
                fabs(widths[1].width - 2*widths[0].width) > 0.01) return 1;
            CFRelease(face);
        }
        CFRelease(base);
    }
    return 0;
}
