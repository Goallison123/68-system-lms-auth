interface FormPopupProps {
  onClose: () => void;
}

export default function FormPopup({
  onClose,
}: FormPopupProps) {
  return (
    <div className="fixed bottom-0 right-[15px] z-[9] border-[3px] border-[#f1f1f1] bg-white p-4 shadow-lg">
      <button
        onClick={onClose}
        className="bg-red-500 text-white px-4 py-2 rounded"
      >
        Close
      </button>
    </div>
  );
}