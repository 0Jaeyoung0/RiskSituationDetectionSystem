import cv2
import os
import shutil
from tkinter import Tk
from tkinter.filedialog import askdirectory

# Tkinter로 디렉토리 선택
def select_directory():
    root = Tk()
    root.withdraw()  # Tkinter 창 숨기기
    dir_path = askdirectory(title="이미지 디렉토리를 선택하세요")
    return dir_path

# 이미지 파일 목록 가져오기
def get_image_files(directory):
    valid_extensions = (".jpg", ".jpeg", ".png", ".bmp", ".tiff")
    return [os.path.normpath(os.path.join(directory, f)) for f in os.listdir(directory) if f.lower().endswith(valid_extensions)]

# 이미지 뷰어 함수
def image_viewer(image_files):
    if not image_files:
        print("선택한 디렉토리에 이미지가 없습니다.")
        return

    output_path = "C:\\Users\\kjy\\Desktop\\temp"
    os.makedirs(output_path, exist_ok=True)

    index = 0
    while True:
        img = cv2.imread(image_files[index])
        if img is None:
            print(f"이미지 파일을 불러올 수 없습니다: {image_files[index]}")
            break

        cv2.imshow("Image Viewer", img)

        key = cv2.waitKey(0) & 0xFF
        if key == 27:
            break
        elif key == ord('d'):  # 'd' 키 -> 다음 이미지
            index = (index + 1) % len(image_files)
        elif key == ord('a'):  # 'a' 키 -> 이전 이미지
            index = (index - 1) % len(image_files)
        elif key == ord('s'):
            base_name = os.path.basename(image_files[index])
            shutil.move(image_files[index], os.path.join(output_path, base_name))
            del image_files[index]
            index %= len(image_files)

    cv2.destroyAllWindows()

# 메인 실행
if __name__ == "__main__":
    directory = select_directory()
    if directory:
        image_files = get_image_files(directory)
        image_viewer(image_files)
    else:
        print("디렉토리를 선택하지 않았습니다.")