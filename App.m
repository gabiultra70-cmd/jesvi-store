#import <UIKit/UIKit.h>

@interface Screen : UIViewController
@property(nonatomic,strong) UILabel *value;
@property(nonatomic,strong) UIButton *action;
@property(nonatomic,strong) UITextField *input;
@property(nonatomic,strong) NSTimer *timer;
@property(nonatomic,strong) NSDate *end;
@property(nonatomic,strong) NSURLSession *session;
@end

@implementation Screen
- (void)viewDidLoad {
    [super viewDidLoad];
    self.view.backgroundColor = UIColor.systemGroupedBackgroundColor;
    NSArray *titles = @[@"Web Check",@"Focus",@"Distance"];
    NSArray *notes = @[@"Time an HTTPS request to example.com. This checks the system network connection outside Safari.",
        @"A 25 minute focus timer. The countdown continues when you leave this screen. No background alerts.",
        @"Enter kilometres to see miles and metres."];
    UILabel *title = [UILabel new];
    title.text = titles[APP];
    title.font = [UIFont systemFontOfSize:38 weight:UIFontWeightHeavy];
    UILabel *note = [UILabel new];
    note.numberOfLines = 0;
    note.textColor = UIColor.secondaryLabelColor;
    note.text = notes[APP];
    self.value = [UILabel new];
    self.value.numberOfLines = 0;
    self.value.font = [UIFont monospacedDigitSystemFontOfSize:32 weight:UIFontWeightSemibold];
    self.value.adjustsFontSizeToFitWidth = YES;
    self.value.minimumScaleFactor = 0.5;
    self.value.text = (@[@"Ready",@"25:00",@"0 mi"])[APP];
    self.action = [UIButton buttonWithConfiguration:UIButtonConfiguration.filledButtonConfiguration primaryAction:nil];
    [self.action setTitle:(@[@"Check connection",@"Start",@"Convert"])[APP] forState:UIControlStateNormal];
    [self.action addTarget:self action:@selector(run) forControlEvents:UIControlEventTouchUpInside];
    UIStackView *stack = [[UIStackView alloc] initWithArrangedSubviews:@[title,note]];
    if (APP == 2) {
        self.input = [UITextField new];
        self.input.placeholder = @"Kilometres";
        self.input.keyboardType = UIKeyboardTypeDecimalPad;
        self.input.borderStyle = UITextBorderStyleRoundedRect;
        [stack addArrangedSubview:self.input];
    }
    [stack addArrangedSubview:self.value];
    [stack addArrangedSubview:self.action];
    stack.axis = UILayoutConstraintAxisVertical;
    stack.spacing = 22;
    stack.translatesAutoresizingMaskIntoConstraints = NO;
    [self.view addSubview:stack];
    UILayoutGuide *g = self.view.safeAreaLayoutGuide;
    [NSLayoutConstraint activateConstraints:@[
        [stack.topAnchor constraintEqualToAnchor:g.topAnchor constant:36],
        [stack.leadingAnchor constraintEqualToAnchor:g.leadingAnchor constant:24],
        [stack.trailingAnchor constraintEqualToAnchor:g.trailingAnchor constant:-24],
        [self.action.heightAnchor constraintEqualToConstant:50]]];
}
- (void)reset {
    [self.timer invalidate];
    self.timer = nil;
    [self.action setTitle:@"Start" forState:UIControlStateNormal];
}
- (void)tick {
    int left = (int)ceil(self.end.timeIntervalSinceNow);
    if (left <= 0) { [self reset]; self.value.text = @"Done"; return; }
    self.value.text = [NSString stringWithFormat:@"%02d:%02d",left/60,left%60];
}
- (void)run {
    if (APP == 2) {
        [self.input resignFirstResponder];
        NSScanner *s = [NSScanner scannerWithString:[self.input.text stringByReplacingOccurrencesOfString:@"," withString:@"."]];
        double km;
        if (![s scanDouble:&km] || !s.isAtEnd || !isfinite(km) || km < 0 || km > 1e9) {
            self.value.text = @"Check the number"; return;
        }
        self.value.text = [NSString stringWithFormat:@"%.5g mi\n%.6g m",km/1.609344,km*1000];
    } else if (APP == 1) {
        if (self.timer) { [self reset]; self.value.text = @"25:00"; return; }
        self.end = [NSDate dateWithTimeIntervalSinceNow:1500];
        [self.action setTitle:@"Reset" forState:UIControlStateNormal];
        self.timer = [NSTimer scheduledTimerWithTimeInterval:1 target:self selector:@selector(tick) userInfo:nil repeats:YES];
        [self tick];
    } else {
        self.action.enabled = NO;
        self.value.text = @"Connecting…";
        NSURLSessionConfiguration *cfg = NSURLSessionConfiguration.ephemeralSessionConfiguration;
        cfg.timeoutIntervalForResource = 15;
        cfg.requestCachePolicy = NSURLRequestReloadIgnoringLocalCacheData;
        self.session = [NSURLSession sessionWithConfiguration:cfg];
        double start = NSProcessInfo.processInfo.systemUptime;
        [[self.session dataTaskWithURL:[NSURL URLWithString:@"https://example.com/"] completionHandler:^(NSData *data, NSURLResponse *res, NSError *error) {
            double elapsed = NSProcessInfo.processInfo.systemUptime - start;
            NSString *result = error ? [NSString stringWithFormat:@"Error %ld\n%@",(long)error.code,error.localizedDescription] :
                [NSString stringWithFormat:@"HTTP %ld",(long)((NSHTTPURLResponse *)res).statusCode];
            dispatch_async(dispatch_get_main_queue(), ^{
                self.value.text = [NSString stringWithFormat:@"%@\n%.2f seconds",result,elapsed];
                self.action.enabled = YES;
                [self.session finishTasksAndInvalidate];
                self.session = nil;
            });
        }] resume];
    }
}
@end

@interface AppDelegate : UIResponder <UIApplicationDelegate>
@property(nonatomic,strong) UIWindow *window;
@end
@implementation AppDelegate
- (BOOL)application:(UIApplication *)application didFinishLaunchingWithOptions:(NSDictionary *)options {
    self.window = [[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
    self.window.rootViewController = [Screen new];
    [self.window makeKeyAndVisible];
    return YES;
}
@end
int main(int argc, char **argv) {
    @autoreleasepool { return UIApplicationMain(argc,argv,nil,NSStringFromClass(AppDelegate.class)); }
}
