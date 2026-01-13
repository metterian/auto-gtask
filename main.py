import sys
import os
import threading
from src.task_generator import process_text_to_google_task, generate_task_from_text, add_task_to_google

# macOS GUI 지원 (선택적)
try:
    from Foundation import NSObject
    from AppKit import (
        NSApplication, NSWindow, NSProgressIndicator, NSMakeRect,
        NSApp, NSBackingStoreBuffered, NSProgressIndicatorStyleSpinning,
        NSWindowStyleMaskBorderless, NSTextField, NSTextAlignmentCenter,
        NSColor, NSVisualEffectView, NSVisualEffectBlendingModeBehindWindow,
        NSVisualEffectMaterialUltraDark, NSFont, NSWindowStyleMaskTitled,
        NSVisualEffectStateActive, NSFontWeightMedium
    )
    import objc
    HAS_MACOS_GUI = True
except ImportError:
    HAS_MACOS_GUI = False

if HAS_MACOS_GUI:
    class LoadingWindow(NSObject):
        window = objc.ivar()
        progress = objc.ivar()
        label = objc.ivar()

        @objc.python_method
        def init(self):
            self = objc.super(LoadingWindow, self).init()
            if self is None:
                return None

            self.window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
                NSMakeRect(0, 0, 240, 120),
                NSWindowStyleMaskBorderless,
                NSBackingStoreBuffered,
                False
            )

            visual_effect_view = NSVisualEffectView.alloc().init()
            visual_effect_view.setTranslatesAutoresizingMaskIntoConstraints_(False)
            visual_effect_view.setMaterial_(NSVisualEffectMaterialUltraDark)
            visual_effect_view.setState_(NSVisualEffectStateActive)
            visual_effect_view.setWantsLayer_(True)
            visual_effect_view.layer().setCornerRadius_(20.0)

            self.window.setTitleVisibility_(1)
            self.window.setStyleMask_(self.window.styleMask() & ~NSWindowStyleMaskTitled)
            self.window.setBackgroundColor_(NSColor.clearColor())
            self.window.setMovableByWindowBackground_(True)
            self.window.setOpaque_(False)
            self.window.setHasShadow_(True)

            content_view = self.window.contentView()
            content_view.addSubview_(visual_effect_view)

            visual_effect_view.leadingAnchor().constraintEqualToAnchor_(content_view.leadingAnchor()).setActive_(True)
            visual_effect_view.trailingAnchor().constraintEqualToAnchor_(content_view.trailingAnchor()).setActive_(True)
            visual_effect_view.topAnchor().constraintEqualToAnchor_(content_view.topAnchor()).setActive_(True)
            visual_effect_view.bottomAnchor().constraintEqualToAnchor_(content_view.bottomAnchor()).setActive_(True)

            self.label = NSTextField.alloc().initWithFrame_(NSMakeRect(20, 70, 200, 30))
            self.label.setStringValue_("태스크 추가 중...")
            self.label.setAlignment_(NSTextAlignmentCenter)
            self.label.setEditable_(False)
            self.label.setBezeled_(False)
            self.label.setDrawsBackground_(False)
            self.label.setTextColor_(NSColor.whiteColor().colorWithAlphaComponent_(0.9))
            self.label.setFont_(NSFont.systemFontOfSize_weight_(16, NSFontWeightMedium))

            self.progress = NSProgressIndicator.alloc().initWithFrame_(NSMakeRect(110, 30, 20, 20))
            self.progress.setStyle_(NSProgressIndicatorStyleSpinning)
            self.progress.setIndeterminate_(True)
            self.progress.startAnimation_(None)

            visual_effect_view.addSubview_(self.label)
            visual_effect_view.addSubview_(self.progress)

            self.window.center()
            return self

        @objc.python_method
        def show(self):
            self.window.orderFrontRegardless()

        @objc.python_method
        def close(self):
            self.window.close()

def run_task_with_gui(text, loading_window):
    """GUI와 함께 태스크 실행"""
    try:
        result = process_text_to_google_task(text)
        print(f"\nGoogle Tasks에 추가됨:")
        print(f"  제목: {result.get('title')}")
        print(f"  ID: {result.get('id')}")
    except Exception as e:
        print(f"오류 발생: {str(e)}")
    finally:
        loading_window.performSelectorOnMainThread_withObject_waitUntilDone_("close", None, False)
        NSApp.performSelectorOnMainThread_withObject_waitUntilDone_("terminate:", None, False)

def run_task_cli(text):
    """CLI 모드로 태스크 실행"""
    try:
        result = process_text_to_google_task(text)
        print(f"\nGoogle Tasks에 추가됨:")
        print(f"  제목: {result.get('title')}")
        print(f"  ID: {result.get('id')}")
    except Exception as e:
        print(f"오류 발생: {str(e)}")

def main():
    if len(sys.argv) < 2:
        print("사용법: python main.py \"할 일 정보\"")
        print("예시: python main.py \"내일 오후 3시까지 특허 명세서 검토\"")
        sys.exit(1)

    text = " ".join(sys.argv[1:])
    if not text:
        print("오류: 입력된 텍스트가 없습니다.")
        sys.exit(1)

    if HAS_MACOS_GUI and sys.platform == 'darwin':
        app = NSApplication.sharedApplication()
        loading_window = LoadingWindow.alloc().init()
        loading_window.show()
        threading.Thread(target=run_task_with_gui, args=(text, loading_window)).start()
        app.run()
    else:
        run_task_cli(text)

if __name__ == "__main__":
    main()
