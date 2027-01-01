#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>

// Serve bundled assets under a stable origin so WebKit can load ES modules
// and retain progress between launches without connecting to a server.
@interface GameAssets : NSObject <WKURLSchemeHandler>
@end

@implementation GameAssets
- (void)webView:(WKWebView *)view startURLSchemeTask:(id<WKURLSchemeTask>)task {
    NSURL *url = task.request.URL;
    NSString *path = url.path;
    if (![url.host isEqualToString:@"localhost"] || ![path hasPrefix:@"/play/"]
        || [path containsString:@".."]) {
        [task didFailWithError:[NSError errorWithDomain:@"Cloudbell" code:403 userInfo:nil]];
        return;
    }
    NSString *file = [NSBundle.mainBundle.resourcePath stringByAppendingPathComponent:path];
    NSData *data = [NSData dataWithContentsOfFile:file];
    if (!data) {
        [task didFailWithError:[NSError errorWithDomain:@"Cloudbell" code:404 userInfo:nil]];
        return;
    }
    NSDictionary *types = @{
        @"html": @"text/html", @"js": @"text/javascript", @"wasm": @"application/wasm",
        @"json": @"application/json", @"png": @"image/png", @"wav": @"audio/wav",
        @"css": @"text/css", @"ttf": @"font/ttf", @"mp3": @"audio/mpeg",
        @"jpg": @"image/jpeg", @"svg": @"image/svg+xml"
    };
    NSString *type = types[path.pathExtension] ?: @"application/octet-stream";
    NSURLResponse *response = [[NSURLResponse alloc] initWithURL:url MIMEType:type
        expectedContentLength:data.length textEncodingName:nil];
    [task didReceiveResponse:response];
    [task didReceiveData:data];
    [task didFinish];
}

- (void)webView:(WKWebView *)view stopURLSchemeTask:(id<WKURLSchemeTask>)task {
    // The synchronous read has no outstanding network operations to cancel.
}
@end

@interface CloudbellApp : UIResponder <UIApplicationDelegate>
@property(nonatomic, strong) UIWindow *window;
@end

@implementation CloudbellApp
- (BOOL)application:(UIApplication *)app didFinishLaunchingWithOptions:(NSDictionary *)options {
    self.window = [[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
    WKWebViewConfiguration *config = [WKWebViewConfiguration new];
    config.mediaTypesRequiringUserActionForPlayback = WKAudiovisualMediaTypeNone;
    config.allowsInlineMediaPlayback = YES;
    [config setURLSchemeHandler:[GameAssets new] forURLScheme:@"cloudbell"];
    WKWebView *game = [[WKWebView alloc] initWithFrame:self.window.bounds configuration:config];
    game.scrollView.scrollEnabled = NO;
    UIViewController *controller = [UIViewController new];
    controller.view = game;
    self.window.rootViewController = controller;
    [self.window makeKeyAndVisible];
    NSURL *entry = [NSURL URLWithString:@"cloudbell://localhost/play/index.html"];
    [game loadRequest:[NSURLRequest requestWithURL:entry]];
    return YES;
}
@end

int main(int argc, char **argv) {
    @autoreleasepool {
        return UIApplicationMain(argc, argv, nil, NSStringFromClass([CloudbellApp class]));
    }
}
