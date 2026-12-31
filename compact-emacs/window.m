// Select only the isolated graphical Emacs window on the macOS runner.
#import <Cocoa/Cocoa.h>

int main(void) {
    @autoreleasepool {
        NSArray *windows = CFBridgingRelease(CGWindowListCopyWindowInfo(
            kCGWindowListOptionOnScreenOnly | kCGWindowListExcludeDesktopElements,
            kCGNullWindowID));
        for (NSDictionary *window in windows) {
            NSString *owner = window[(__bridge id)kCGWindowOwnerName];
            if (![owner.lowercaseString containsString:@"emacs"]) continue;
            NSDictionary *bounds = window[(__bridge id)kCGWindowBounds];
            if ([bounds[@"Width"] intValue] < 500 || [bounds[@"Height"] intValue] < 250) continue;
            printf("%d\n", [window[(__bridge id)kCGWindowNumber] intValue]);
            return 0;
        }
    }
    return 1;
}
